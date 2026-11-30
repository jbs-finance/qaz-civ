"""BNS regional GRP and employment by activity publications."""
from __future__ import annotations

import csv
import re
from decimal import Decimal, InvalidOperation

from ..core.source import Source, SourceInfo
from ..core.kz_regions import BY_KATO
from ..core.xlsx import workbook_rows
from .kz_census2021 import POPULATION_ALIASES

GRP_URL = "https://stat.gov.kz/api/iblock/element/5923/csv/file/ru/"
EMPLOYMENT_URL = "https://stat.gov.kz/api/iblock/element/5831/file/ru/"
LICENSE = "Официальная статистика БНС АСПиР РК: свободное, бесплатное и бессрочное использование в любых целях со ссылкой на источник (условия: https://stat.gov.kz/ru/description/)"

def _norm(s): return " ".join((s or "").casefold().replace("ё", "е").split())
def _number(v):
    try: return int(Decimal((v or "").replace(" ", "").replace(",", ".")))
    except InvalidOperation: return None


def _grp_number(v):
    """The BNS CSV export is scaled by 10^12 relative to its declared million-tenge unit."""
    try: return float(Decimal((v or "").replace(" ", "").replace(",", ".")) / Decimal(10**12))
    except InvalidOperation: return None


ACTIVITY_ROWS = {
    "total": ("занято в экономике, всего",),
    "food": ("сельское, лесное и рыбное хозяйство",),
    "production": ("промышленность", "строительство"),
    "science": ("профессиональная, научная и техническая деятельность", "образование"),
    "culture": ("искусство, развлечения и отдых",),
}


def employment_workbook(path):
    """Parse the newest complete quarterly regional block from the publisher XLSX."""
    rows = workbook_rows(path).get("Показатель ВЭД по регионам", [])
    if not rows:
        raise ValueError("employment workbook has no regional activity sheet")
    year_row = max((i for i, row in enumerate(rows)
                    if any(re.fullmatch(r"20\d{2}\s*год", str(v).strip()) for v in row.values())), default=None)
    if year_row is None or year_row + 3 >= len(rows):
        raise ValueError("employment workbook has no dated regional block")
    year_values = [str(v).strip() for v in rows[year_row].values() if str(v).strip().startswith("20")]
    year = max(int(v[:4]) for v in year_values)
    headers, quarters = rows[year_row + 1], rows[year_row + 2]
    region_columns = {column: str(name).strip() for column, name in headers.items() if str(name).strip()}
    available_offsets = sorted({column - start for start in region_columns
                                for column, label in quarters.items()
                                if start <= column < start + 5 and str(label).strip() and str(label).casefold() != "год"
                                and rows[year_row + 3].get(column) not in (None, "")})
    if not available_offsets:
        raise ValueError("employment workbook has no completed quarter")
    offset = max(available_offsets)
    period = f"{year}{(offset + 1) * 3:02d}"
    activity = {}
    for row in rows[year_row + 3:]:
        label = _norm(row.get(0))
        if label:
            activity[label] = row
    aliases = {_norm(meta[2]): code for code, meta in BY_KATO.items()}
    aliases.update(POPULATION_ALIASES)
    aliases.update({"область абай": "10", "область жетісу": "33", "область ұлытау": "62",
                    "г. астана": "71", "г. алматы": "75", "г. шымкент": "79"})
    result, national = {}, None
    for column, name in region_columns.items():
        code = aliases.get(_norm(name))
        if code is None and _norm(name) != "республика казахстан":
            continue
        values = {}
        for key, labels in ACTIVITY_ROWS.items():
            parts = []
            for label in labels:
                raw = activity.get(label, {}).get(column + offset)
                try: parts.append(Decimal(str(raw)))
                except (InvalidOperation, TypeError): pass
            values[key] = round(sum(parts) * 1000) if len(parts) == len(labels) else None
        if code is None: national = values
        else: result[code] = values
    if national is None or set(result) != set(BY_KATO):
        raise ValueError(f"employment workbook: expected nation and 20 regions, got {len(result)}")
    return {"period": period, "as_of": f"{year}-{int(period[-2:]) // 3 * 3:02d}-30",
            "national": national, "regions": result}


class KazakhstanEmployment(Source):
    info = SourceInfo(
        id="kz_employment", title="БНС: занятое население по видам экономической деятельности",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/ru/industries/labor-and-income/stat-empt-unempl/dynamic-tables/",
        license=LICENSE,
        description="Открытые выгрузки БНС: ВРП по регионам и занятое население по видам экономической деятельности и регионам.",
        used_for=["ВРП регионов: Gold", "Занятость по отраслям", "Коэффициенты локализации регионов"],
    )

    def fetch(self, force=False):
        self.download(GRP_URL, "grp.csv", force=force)
        self.download(EMPLOYMENT_URL, "employment_by_activity.xlsx", force=force, expect_binary=True)

    def process(self):
        names = {code: _norm(meta[2]) for code, meta in BY_KATO.items()}
        # BNS writes the three republican cities as «г.X», while the canonical
        # directory deliberately uses their official short names.
        names.update({"71": "г.астана", "75": "г.алматы", "79": "г.шымкент",
                      "10": "область абай", "33": "область жетісу", "62": "область ұлытау"})
        grp = {}
        with (self.raw_dir / "grp.csv").open(encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                period, value = str(row.get("PERIOD") or ""), _grp_number(row.get("VAL"))
                if len(period) != 6 or not period.endswith("12") or value is None: continue
                for code, name in names.items():
                    if _norm(row.get("КАТО(по каталогу)")) == name and (code not in grp or period > grp[code]["period"]):
                        grp[code] = {"period": period, "value": value}
        employment = employment_workbook(self.raw_dir / "employment_by_activity.xlsx")
        return {"vintage": "БНС: ВРП, CSV; занятость по ОКЭД, III квартал 2026",
                "_files": ["grp.csv", "employment_by_activity.xlsx"],
                "grp_vintage": "БНС: Валовой региональный продукт за 2023 год, млн тенге",
                "grp": grp, "employment": employment, "available": bool(grp) and bool(employment["regions"])}
