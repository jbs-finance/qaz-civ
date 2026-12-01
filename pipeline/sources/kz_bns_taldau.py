"""Official regional indicators from the public Taldau API.

The adapter uses only the documented, unauthenticated API.  Every response is
cached as raw JSON, then reduced to the 20 current first level KATO units.  An
obsolete South Kazakhstan row is never reassigned to current territories.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Decimal
from urllib.parse import urlencode

from ..core.kz_regions import BY_KATO
from ..core.source import Source, SourceInfo
from ._kz_bns_common import LICENSE


API = "https://taldau.stat.gov.kz/ru/Api"
HOMEPAGE = "https://taldau.stat.gov.kz/ru/Api/Dev"


@dataclass(frozen=True)
class Indicator:
    index_id: int
    code: str
    name: str
    period_id: int
    terms: str
    dictionaries: str
    segment_index: int
    unit: str
    conversion: str


INDICATORS = {
    "gdp": Indicator(2709379, "111208", "Валовой внутренний продукт методом производства", 7,
                     "741880", "67", 0, "млн тенге", "тенге / 1 000 000"),
    "gdp_per_capita": Indicator(2709380, "111209", "Валовой внутренний продукт на душу населения", 9,
                                "741880", "67", 0, "тенге на человека", "без пересчета"),
    "grp_volume_growth": Indicator(2979005, "11120801", "Индекс физического объема ВРП", 7,
                                   "741880", "67", 0, "доля", "(индекс в процентах - 100) / 100"),
    "investment": Indicator(701827, "161101", "Инвестиции в основной капитал", 7,
                            "741880,741885,807855", "68,1212,459", 5,
                            "млн тенге", "тенге / 1 000 000"),
    "industry": Indicator(701592, "15110101", "Объем производства промышленной продукции", 8,
                          "741880,741917,3079117", "68,776,4303", 0,
                          "млн тенге", "тенге / 1 000 000"),
    "agriculture": Indicator(701189, "14110101", "Валовой выпуск продукции сельского хозяйства", 8,
                             "741880,450122,734928", "67,488,773", 0,
                             "млн тенге", "тенге / 1 000 000"),
    "income": Indicator(704447, "641101", "Среднедушевые номинальные денежные доходы населения", 5,
                        "741880", "67", 0, "тенге в месяц", "округление до тенге"),
    "unemployment": Indicator(702944, "25160101", "Уровень безработицы", 5,
                              "741880,741917,741935,3805694,4197331", "67,749,576,1773,1793", 0,
                              "доля рабочей силы", "проценты / 100"),
    "prices": Indicator(703076, "261601", "Индекс потребительских цен", 8,
                        "741880,2695732,4772381", "67,848,2753", 0,
                        "изменение цен, доля", "(индекс в процентах - 100) / 100"),
}


def _params(indicator: Indicator) -> dict:
    return {
        "p_measure_id": 1,
        "p_index_id": indicator.index_id,
        "p_period_id": indicator.period_id,
        "p_terms": indicator.terms,
        "p_term_id": 741880,
        "p_dicIds": indicator.dictionaries,
    }


def _url(endpoint: str, params: dict) -> str:
    return f"{API}/{endpoint}?{urlencode(params)}"


def _date_key(value: str) -> tuple[int, int, int]:
    day, month, year = map(int, value.split("."))
    return year, month, day


def _convert(key: str, value: Decimal):
    if key in {"gdp", "investment", "industry", "agriculture"}:
        return float(value / Decimal(1_000_000))
    if key in {"unemployment"}:
        return float(value / Decimal(100))
    if key in {"grp_volume_growth", "prices"}:
        return float((value - Decimal(100)) / Decimal(100))
    if key in {"income"}:
        return int(value.quantize(Decimal("1")))
    return float(value)


def parse_indicator(key: str, periods: dict, rows: list[dict]) -> dict:
    indicator = INDICATORS[key]
    calendar = {
        field: {"period": name, "date": date}
        for field, name, date in zip(periods.get("dateList", []), periods.get("periodNameList", []),
                                     periods.get("datesToDraw", []))
    }
    regional = {}
    for row in rows:
        code = str(row.get("code") or "")[:2]
        if code not in BY_KATO:
            continue
        observations = {}
        for field, meta in calendar.items():
            raw = row.get("y" + field)
            if raw not in (None, ""):
                observations[meta["date"]] = {
                    "period": meta["period"], "date": meta["date"], "value": _convert(key, Decimal(str(raw)))
                }
        regional[code] = observations
    missing = sorted(set(BY_KATO) - set(regional))
    if missing:
        raise ValueError(f"Taldau {indicator.code}: no current KATO rows for {missing}")
    common_dates = set.intersection(*(set(values) for values in regional.values()))
    recent = [date for date in common_dates if _date_key(date)[0] >= 2025]
    if not recent:
        raise ValueError(f"Taldau {indicator.code}: no complete 2025 or 2026 period")
    as_of = max(recent, key=_date_key)
    history = {
        code: [values[date] for date in sorted(values, key=_date_key) if _date_key(date)[0] >= 2020]
        for code, values in regional.items()
    }
    return {
        "indicator_id": indicator.index_id, "code": indicator.code, "name": indicator.name,
        "url": f"https://taldau.stat.gov.kz/ru/NewIndex/GetIndex/{indicator.index_id}",
        "unit": indicator.unit, "conversion": indicator.conversion,
        "period": regional[next(iter(BY_KATO))][as_of]["period"], "as_of": as_of,
        "regions": {code: regional[code][as_of]["value"] for code in BY_KATO}, "history": history,
    }


class KazakhstanBnsTaldau(Source):
    info = SourceInfo(
        id="kz_bns_taldau", title="БНС: региональные показатели ИАС Талдау",
        publisher="Бюро национальной статистики Республики Казахстан", homepage=HOMEPAGE,
        license=LICENSE,
        description=("Открытый API Талдау без авторизации. Публикуются только последние полные периоды "
                     "2025 или 2026 года для 20 действующих регионов КАТО."),
        used_for=["ВРП", "ВРП на душу", "Индекс физического объема ВРП",
                  "Инвестиции", "Промышленность", "Сельское хозяйство", "Доходы",
                  "Безработица", "Индекс потребительских цен"],
    )

    def fetch(self, force=False):
        for key, indicator in INDICATORS.items():
            params = _params(indicator)
            self.download(_url("GetIndexPeriods", params), f"{key}_periods.json", force=force)
            tree_params = {**params, "idx": indicator.segment_index, "p_parent_id": 741880}
            self.download(_url("GetIndexTreeData", tree_params), f"{key}_regions.json", force=force)

    def process(self):
        data, files = {}, []
        for key in INDICATORS:
            period_file, region_file = f"{key}_periods.json", f"{key}_regions.json"
            periods = json.loads((self.raw_dir / period_file).read_text())
            rows = json.loads((self.raw_dir / region_file).read_text())
            data[key] = parse_indicator(key, periods, rows)
            files.extend([period_file, region_file])
        return {"vintage": "БНС, ИАС Талдау: последние полные периоды 2025 и 2026 годов",
                "_files": files, "indicators": data}
