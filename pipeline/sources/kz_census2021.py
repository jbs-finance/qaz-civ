"""Open BNS population publications, read with the standard library only."""
from __future__ import annotations

import csv
from decimal import Decimal, InvalidOperation

from ..core.source import Source, SourceInfo
from ..core.xlsx import sheet_names, workbook_rows
from ..core.kz_regions import BY_KATO


POPULATION_URL = "https://stat.gov.kz/api/iblock/element/348013/file/ru/"
DISTRICT_POPULATION_URL = "https://stat.gov.kz/api/iblock/element/6584/csv/file/ru/"
LICENSE = "Официальная статистика БНС АСПиР РК: свободное, бесплатное и бессрочное использование в любых целях со ссылкой на источник (условия: https://stat.gov.kz/ru/description/)"

POPULATION_ALIASES = {
    "абай": "10", "акмолинская": "11", "актюбинская": "15", "алматинская": "19",
    "атырауская": "23", "западно-казахстанская": "27", "жамбылская": "31",
    "жетісу": "33", "карагандинская": "35", "костанайская": "39",
    "кызылординская": "43", "мангистауская": "47", "павлодарская": "55",
    "северо-казахстанская": "59", "туркестанская": "61", "ұлытау": "62",
    "восточно-казахстанская": "63", "г. астана": "71", "г. алматы": "75",
    "г. шымкент": "79",
}
REGION_NAMES = {" ".join(meta[2].casefold().replace("ё", "е").split()): code for code, meta in BY_KATO.items()}
REGION_NAMES.update({
    "область абай": "10", "область жетісу": "33", "область ұлытау": "62",
    "г.астана": "71", "г.алматы": "75", "г.шымкент": "79",
})
CENSUS_ATTEMPTS = [
    {"url": "https://stat.gov.kz/api/iblock/element/99300/file/ru/",
     "response": "HTTP 200, application/pdf: Население Республики Казахстан, I том"},
    {"url": "https://stat.gov.kz/api/iblock/element/101411/file/ru/",
     "response": "HTTP 200, application/pdf: Образование в Республике Казахстан"},
    {"url": "https://stat.gov.kz/api/iblock/element/102319/file/ru/",
     "response": "HTTP 200, application/pdf: Занятость населения в Республике Казахстан, I том"},
]


def _norm(value):
    return " ".join((value or "").casefold().replace("ё", "е").split())


def _integer(value):
    try:
        return int(Decimal(str(value).replace(" ", "").replace(",", ".")))
    except (InvalidOperation, ValueError):
        return None


def xlsx_sheet_names(path):
    """Backward-compatible public helper used by the tests."""
    return sheet_names(path)


def population_workbook(path):
    """Return the 1 October 2026 national total and all 20 first-level units."""
    rows = workbook_rows(path).get("1.", [])
    states, national = {}, None
    in_all_population = False
    for row in rows:
        label = str(row.get(0, "")).strip()
        if label == "Все население":
            in_all_population = True
            continue
        if label in {"Городское население", "Сельское население"}:
            break
        if not in_all_population:
            continue
        value = _integer(row.get(5))
        if _norm(label) == "республика казахстан":
            national = value
        elif _norm(label) in POPULATION_ALIASES and value is not None:
            states[POPULATION_ALIASES[_norm(label)]] = value
    if national is None or set(states) != set(BY_KATO):
        raise ValueError(f"population workbook: expected nation and 20 regions, got {len(states)}")
    return {"as_of": "2026-10-01", "national": national, "states": states}


def district_population_csv(path):
    """Read the newest all-population row for regions and second-level units."""
    with open(path, encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    periods = [str(row.get("PERIOD") or "") for row in rows]
    period = max((p for p in periods if len(p) == 6), default=None)
    if period is None:
        raise ValueError("district population CSV has no period")
    selected = [row for row in rows if row.get("PERIOD") == period
                and _norm(row.get("СПТМ (по каталогу)")) == "всего"]
    regions, districts, national = {}, [], None
    for row in selected:
        name, value = str(row.get("КАТО(по каталогу)") or "").strip(), _integer(row.get("VAL"))
        normalized = _norm(name)
        if normalized == "республика казахстан":
            national = value
        elif normalized in REGION_NAMES:
            regions[REGION_NAMES[normalized]] = value
        elif value is not None:
            districts.append({"name": name, "population": value})
    if national is None or set(regions) != set(BY_KATO):
        raise ValueError(f"district population CSV: expected nation and 20 regions, got {len(regions)}")
    return {"period": period, "as_of": f"{period[:4]}-01-01", "national": national,
            "regions": regions, "districts": districts}

class KazakhstanCensus2021(Source):
    info = SourceInfo(
        id="kz_census2021", title="БНС: численность населения и Национальная перепись 2021",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/ru/national/2021/",
        license=LICENSE,
        description="Открытая XLSX публикация БНС о численности населения. Переписные показатели публикуются только при наличии сопоставимого регионального файла.",
        used_for=["Население регионов и районов", "City View: перепись 2021, где опубликована"],
    )

    def fetch(self, force=False):
        self.download(POPULATION_URL, "population_2026-10.xlsx", force=force, expect_binary=True)
        self.download(DISTRICT_POPULATION_URL, "population_by_district.csv", force=force)

    def process(self):
        path = self.raw_dir / "population_2026-10.xlsx"
        district_path = self.raw_dir / "population_by_district.csv"
        return {"vintage": "БНС: население регионов на 1 октября 2026 года; районов на начало 2025 года",
                "_files": ["population_2026-10.xlsx", "population_by_district.csv"],
                "sheets": xlsx_sheet_names(path), "population": population_workbook(path),
                "district_population": district_population_csv(district_path),
                "census2021": {"available": False, "attempts": CENSUS_ATTEMPTS,
                    "reason": "На странице итогов переписи 2021 найдены PDF, но не XLSX. PDF не разбирается пайплайном без внешней библиотеки."}}
