"""BNS housing-market prices for major cities, October 2026."""

from ..core.source import Source, SourceInfo
from ..core.xlsx import workbook_rows
from ._kz_bns_common import LICENSE, number

URL = "https://stat.gov.kz/api/iblock/element/421054/file/en/"


def housing_workbook(path):
    rows = workbook_rows(path).get("2", [])
    national_row = rows[3] if len(rows) > 3 else {}
    national = {"new": number(national_row.get(1), integer=True), "resale": number(national_row.get(2), integer=True),
                "rent": number(national_row.get(3), integer=True)}
    cities = {}
    for row in rows[4:24]:
        name = str(row.get(0) or "").strip()
        if name:
            cities[name] = {"new": number(row.get(1), integer=True), "resale": number(row.get(2), integer=True),
                            "rent": number(row.get(3), integer=True)}
    if any(value is None for value in national.values()) or len(cities) != 20 or any(None in values.values() for values in cities.values()):
        raise ValueError(f"housing workbook: expected 20 complete city rows, got {len(cities)}")
    return {"period": "2026-10", "as_of": "2026-10", "unit": "тенге за м²", "national": national, "cities": cities}


class KazakhstanBnsHousing(Source):
    info = SourceInfo(
        id="kz_bns_housing", title="БНС: цены на рынке жилья, октябрь 2026 года",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/en/industries/economy/prices/spreadsheets/?name=37814",
        license=LICENSE,
        description="Средние цены продажи нового жилья, перепродажи квартир и аренды благоустроенного жилья в 20 крупных городах. Это цена жилья за м², не стоимость земли и не показатель всей области.",
        used_for=["Линза цены нового жилья в крупных городах", "Поля крупных городов"],
    )

    def fetch(self, force=False):
        self.download(URL, "housing_2026-10.xlsx", force=force, expect_binary=True)

    def process(self):
        return {"vintage": "БНС: цены жилья, октябрь 2026 года", "_files": ["housing_2026-10.xlsx"],
                **housing_workbook(self.raw_dir / "housing_2026-10.xlsx")}
