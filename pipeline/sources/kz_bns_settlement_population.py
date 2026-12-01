"""BNS 2021 census population by settlement, published as an open XLSX."""
from __future__ import annotations

import re

from ..core.source import Source, SourceInfo
from ..core.xlsx import workbook_rows
from .kz_census2021 import LICENSE


SETTLEMENT_POPULATION_URL = (
    "https://stat.gov.kz/upload/medialibrary/93d/msehzbw870uc729ejpv5eynfszawxgep/"
    "%D0%A7%D0%B8%D1%81%D0%BB%D0%B5%D0%BD%D0%BD%D0%BE%D1%81%D1%82%D1%8C%20"
    "%D0%BD%D0%B0%D1%81%D0%B5%D0%BB%D0%B5%D0%BD%D0%B8%D1%8F%20%D0%A0%D0%B5%D1%81%D0%BF%D1%83%D0%B1%D0%BB%D0%B8%D0%BA%D0%B8%20"
    "%D0%9A%D0%B0%D0%B7%D0%B0%D1%85%D1%81%D1%82%D0%B0%D0%BD%20%D0%BF%D0%BE%20%D1%8D%D1%82%D0%BD%D0%BE%D1%81%D0%B0%D0%BC%2C%20"
    "%D0%BD%D0%B0%D1%81%D0%B5%D0%BB%D0%B5%D0%BD%D0%BD%D1%8B%D0%BC%20%D0%BF%D1%83%D0%BD%D0%BA%D1%82%D0%B0%D0%BC%20%D0%B8%20"
    "%D0%BF%D0%BE%20%D0%B2%D0%BE%D0%B7%D1%80%D0%B0%D1%81%D1%82%D0%B0%D0%BC%20%281%29.xlsx"
)
HOMEPAGE = "https://stat.gov.kz/ru/national/2021/"
RELEASE_DATE = "2025-11-28"
DATA_YEAR = 2021


def settlement_population_workbook(path):
    """Read exact settlement totals from table 3.1 of the census workbook."""
    workbook = workbook_rows(path)
    rows = workbook.get("3.1", [])
    if len(rows) < 4 or str(rows[2].get(2, "")).strip() != "Наименование\\Возраст":
        raise ValueError("settlement population workbook has an unexpected 3.1 sheet")

    cover = " ".join(str(value) for row in workbook.get("Обложка", []) for value in row.values())
    match = re.search(r"Дата опубликования:\s*(\d{2})\.(\d{2})\.(\d{4})", cover)
    release_date = f"{match.group(3)}-{match.group(2)}-{match.group(1)}" if match else None
    if release_date != RELEASE_DATE:
        raise ValueError(f"settlement population workbook release date is {release_date!r}")

    settlements = []
    for row in rows[3:]:
        level = str(row.get(0) or "").strip()
        kato = str(row.get(1) or "").strip()
        name = str(row.get(2) or "").strip()
        value = str(row.get(3) or "").strip()
        # Level 4 is a populated place.  The three republican cities are level 1
        # in KATO, so retain level 1 rows only when BNS explicitly prefixes them as cities.
        if not (level == "4" or level == "1" and name.casefold().startswith("г.")):
            continue
        if not (len(kato) == 9 and kato.isdigit() and value.isdigit()):
            continue
        settlements.append({"kato": kato, "name": name, "population": int(value), "level": int(level)})
    if len(settlements) < 7_000:
        raise ValueError(f"settlement population workbook: only {len(settlements)} settlement rows")
    return {
        "year": DATA_YEAR,
        "as_of": str(DATA_YEAR),
        "release_date": release_date,
        "settlements": settlements,
    }


class KazakhstanBnsSettlementPopulation(Source):
    info = SourceInfo(
        id="kz_bns_settlement_population",
        title="БНС: численность населения по населенным пунктам, перепись 2021",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage=HOMEPAGE,
        license=LICENSE,
        description=(
            "Открытый сборник БНС, опубликованный 28 ноября 2025 года. "
            "Таблица 3.1 содержит итоги переписи 2021 года по КАТО и населенным пунктам."
        ),
        used_for=["Население городов и поселков при отсутствии более свежей отдельной строки БНС"],
    )

    def fetch(self, force=False):
        self.download(
            SETTLEMENT_POPULATION_URL,
            "settlement_population_census2021.xlsx",
            force=force,
            expect_binary=True,
        )

    def process(self):
        filename = "settlement_population_census2021.xlsx"
        data = settlement_population_workbook(self.raw_dir / filename)
        return {
            "vintage": "БНС, итоги переписи 2021 года по населенным пунктам, выпуск 28.11.2025",
            "_files": [filename],
            **data,
        }
