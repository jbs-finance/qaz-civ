"""BNS interregional migration for 2025."""

from ..core.source import Source, SourceInfo
from ..core.xlsx import workbook_rows
from ._kz_bns_common import LICENSE, number, region_code, require_regions

URL = "https://stat.gov.kz/api/iblock/element/413913/file/en/"


def migration_workbook(path):
    rows = workbook_rows(path).get("4", [])
    result = {}
    for row in rows:
        code = region_code(row.get(0))
        if code:
            result[code] = {"net": number(row.get(16), integer=True),
                            "arrivals": number(row.get(17), integer=True),
                            "departures": number(row.get(18), integer=True)}
    require_regions(result, "migration workbook")
    for code, values in result.items():
        if None in values.values() or values["arrivals"] - values["departures"] != values["net"]:
            raise ValueError(f"migration workbook: inconsistent interregional flow for {code}")
    return {"period": "2025", "as_of": "2025", "regions": result}


class KazakhstanBnsMigration(Source):
    info = SourceInfo(
        id="kz_bns_migration", title="БНС: миграция населения Республики Казахстан за 2025 год",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/en/industries/social-statistics/demography/publications/478029/",
        license=LICENSE,
        description="Межрегиональные прибытия, выбытия и сальдо. Показатель описывает зарегистрированные перемещения, а не причинную привлекательность региона.",
        used_for=["Линза межрегионального миграционного сальдо", "Карточки регионов"],
    )

    def fetch(self, force=False):
        self.download(URL, "migration_2025.xlsx", force=force, expect_binary=True)

    def process(self):
        return {"vintage": "БНС: миграция населения за 2025 год", "_files": ["migration_2025.xlsx"],
                **migration_workbook(self.raw_dir / "migration_2025.xlsx")}
