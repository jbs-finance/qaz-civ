"""Regional religion and ethnicity from the official 2021 census PDF."""

from __future__ import annotations

import csv
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

from ..core.source import Source, SourceInfo
from ._kz_bns_common import LICENSE


PDF_URL = "https://stat.gov.kz/upload/medialibrary/e62/b1e0sokkht34a1iyu2qdmu30dayt6sz1/%D0%9A%D1%80%D0%B0%D1%82%D0%BA%D0%B8%D0%B5%20%D0%B8%D1%82%D0%BE%D0%B3%D0%B8%20%D0%9F%D0%B5%D1%80%D0%B5%D0%BF%D0%B8%D1%81%D0%B8%20%D0%BD%D0%B0%D1%81%D0%B5%D0%BB%D0%B5%D0%BD%D0%B8%D1%8F.pdf"
PDF_FILE = "census2021_brief_results_ru.pdf"
DATA_DIR = Path(__file__).resolve().parents[1] / "data"
RELIGION_CSV = DATA_DIR / "kz_census2021_religion.csv"
ETHNICITY_CSV = DATA_DIR / "kz_census2021_ethnicity.csv"
EXPECTED_RELIGION = {"islam", "christian", "judaism", "buddhism", "other", "refused", "nonbeliever"}
EXPECTED_ETHNICITY = {
    "kazakh", "russian", "uzbek", "ukrainian", "uyghur", "german", "tatar", "azerbaijani", "korean",
    "turk", "dungan", "belarusian", "tajik", "kurd", "polish", "kyrgyz", "chechen",
    "other_or_unspecified",
}
LEGACY_AGGREGATES = {"19+33", "35+62", "63+10"}


def _decimal(value: str, label: str) -> float:
    try:
        return float(Decimal(value))
    except InvalidOperation as exc:
        raise ValueError(f"{label}: invalid decimal {value!r}") from exc


def read_profile(path: Path, expected_groups: set[str]) -> dict[str, dict]:
    """Read a generated CSV and enforce its exhaustive regional distributions."""
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected_fields = ["kato", "region", "group", "persons", "share", "pdf_page"]
    if not rows or list(rows[0]) != expected_fields:
        raise ValueError(f"{path.name}: expected columns {expected_fields}")
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["kato"]].append(row)
    if len(grouped) != 17 or set(grouped) & {"00"}:
        raise ValueError(f"{path.name}: expected 17 source geographies without the national row")
    result = {}
    for kato, items in grouped.items():
        groups = {row["group"] for row in items}
        if groups != expected_groups or len(items) != len(groups):
            raise ValueError(f"{path.name}: {kato}: unexpected or duplicate groups")
        values = {}
        for row in items:
            persons = int(row["persons"])
            share = _decimal(row["share"], f"{path.name}:{kato}:{row['group']}")
            if persons < 0 or not 0 <= share <= 1:
                raise ValueError(f"{path.name}: {kato}:{row['group']}: invalid value")
            values[row["group"]] = {"persons": persons, "share": share}
        share_sum = sum(value["share"] for value in values.values())
        if abs(share_sum - 1) > 0.005:
            raise ValueError(f"{path.name}: {kato}: shares sum to {share_sum:.6f}")
        total = round(sum(value["persons"] for value in values.values()))
        result[kato] = {
            "region": items[0]["region"],
            "total": total,
            "groups": values,
            "dominant": max(values, key=lambda key: values[key]["persons"]),
            "pdf_page": int(items[0]["pdf_page"]),
        }
    return result


class KazakhstanCensus2021Religion(Source):
    info = SourceInfo(
        id="kz_census2021_religion",
        title="БНС: краткие итоги Национальной переписи населения 2021 года",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/ru/national/2021/",
        license=LICENSE,
        description=("Официальный PDF с региональными таблицами национального состава и вероисповедания. "
                     "География соответствует дате переписи до образования областей Абай, Жетісу и Ұлытау; "
                     "дореформенные агрегаты не распределяются между новыми областями."),
        used_for=["Линза вероисповедания", "Линза национального состава", "Карточка региона: религия и культура"],
    )

    def fetch(self, force=False):
        self.download(PDF_URL, PDF_FILE, force=force, expect_binary=True)

    def process(self):
        religion = read_profile(RELIGION_CSV, EXPECTED_RELIGION)
        ethnicity = read_profile(ETHNICITY_CSV, EXPECTED_ETHNICITY)
        if set(religion) != set(ethnicity):
            raise ValueError("religion and ethnicity CSV geographies differ")
        return {
            "vintage": "Национальная перепись населения 2021 года",
            "_files": [PDF_FILE],
            "year": 2021,
            "source_geographies": 17,
            "exact_current_regions": 14,
            "legacy_aggregates": sorted(LEGACY_AGGREGATES),
            "boundary_note": ("Таблицы отражают границы на момент переписи. Алматинская, Карагандинская и "
                              "Восточно-Казахстанская области включают территории позднее образованных "
                              "областей Жетісу, Ұлытау и Абай соответственно."),
            "religion": religion,
            "ethnicity": ethnicity,
        }
