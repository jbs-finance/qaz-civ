"""BNS regional labour market, third quarter 2026."""

from ..core.source import Source, SourceInfo
from ..core.xlsx import workbook_rows
from ._kz_bns_common import LICENSE, number, region_code, require_regions

URL = "https://stat.gov.kz/api/iblock/element/511734/file/en/"


def labor_workbook(path):
    rows = workbook_rows(path).get("7.1", [])
    national_row = rows[5] if len(rows) > 5 else {}
    national = {"labor_force": number(national_row.get(1), integer=True),
                "employed": number(national_row.get(3), integer=True),
                "unemployed": number(national_row.get(6), integer=True),
                "unemployment": number(national_row.get(7)) / 100}
    result = {}
    # Rows 6..25 are the first, all-population regional block. Later blocks split sex and settlement type.
    for row in rows[6:26]:
        code = region_code(row.get(0))
        if code:
            result[code] = {"labor_force": number(row.get(1), integer=True),
                            "employed": number(row.get(3), integer=True),
                            "unemployed": number(row.get(6), integer=True),
                            "unemployment": number(row.get(7)) / 100}
    require_regions(result, "labor workbook")
    for code, values in {"Republic of Kazakhstan": national, **result}.items():
        if any(v is None for v in values.values()) or values["labor_force"] != values["employed"] + values["unemployed"]:
            raise ValueError(f"labor workbook: inconsistent totals for {code}")
    return {"period": "2026-Q3", "as_of": "2026-Q3", "national": national, "regions": result}


class KazakhstanBnsLabor(Source):
    info = SourceInfo(
        id="kz_bns_labor", title="БНС: ситуация на рынке труда, III квартал 2026 года",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/en/industries/labor-and-income/stat-empt-unempl/publications/520687/",
        license=LICENSE,
        description="Региональные оценки рабочей силы, занятых, безработных и уровня безработицы по выборочному обследованию домашних хозяйств.",
        used_for=["Занятость регионов", "Линза безработицы", "Карточки регионов"],
    )

    def fetch(self, force=False):
        self.download(URL, "labor_2026_q3.xlsx", force=force, expect_binary=True)

    def process(self):
        return {"vintage": "БНС: рынок труда, III квартал 2026 года", "_files": ["labor_2026_q3.xlsx"],
                **labor_workbook(self.raw_dir / "labor_2026_q3.xlsx")}
