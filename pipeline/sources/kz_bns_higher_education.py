"""BNS higher-education students by region, 2025/26 academic year."""

from ..core.source import Source, SourceInfo
from ..core.xlsx import workbook_rows
from ._kz_bns_common import LICENSE, number, region_code, require_regions

URL = "https://stat.gov.kz/api/iblock/element/470871/file/en/"


def higher_education_workbook(path):
    rows = workbook_rows(path).get("2", [])
    result = {}
    for row in rows[7:27]:
        code = region_code(row.get(0))
        if code:
            result[code] = {"students": number(row.get(1), integer=True)}
    require_regions(result, "higher education workbook")
    if any(row["students"] is None for row in result.values()):
        raise ValueError("higher education workbook: suppressed student total")
    national = number(rows[6].get(1), integer=True)
    if sum(row["students"] for row in result.values()) != national:
        raise ValueError("higher education workbook: regional students do not sum to national total")
    return {"period": "2025/26", "as_of": "2025/26", "national": national, "regions": result}


class KazakhstanBnsHigherEducation(Source):
    info = SourceInfo(
        id="kz_bns_higher_education", title="БНС: высшее образование на начало 2025/26 учебного года",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/en/industries/socialstatistics/stat-edu-science-inno/publications/470854/",
        license=LICENSE,
        description="Число студентов организаций высшего и послевузовского образования по регионам на начало учебного года.",
        used_for=["Линза студентов высшего образования", "Карточки регионов"],
    )

    def fetch(self, force=False):
        self.download(URL, "higher_education_2025-26.xlsx", force=force, expect_binary=True)

    def process(self):
        return {"vintage": "БНС: высшее образование, 2025/26 учебный год",
                "_files": ["higher_education_2025-26.xlsx"],
                **higher_education_workbook(self.raw_dir / "higher_education_2025-26.xlsx")}
