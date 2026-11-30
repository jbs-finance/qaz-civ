"""BNS regional wages, latest released quarter available for this phase."""

from ..core.source import Source, SourceInfo
from ..core.xlsx import workbook_rows
from ._kz_bns_common import LICENSE, number, region_code, require_regions

URL = "https://stat.gov.kz/api/iblock/element/514504/file/en/"


def wages_workbook(path):
    rows = workbook_rows(path).get("7.", [])
    national = {"average_monthly": number((rows[4] if len(rows) > 4 else {}).get(1), integer=True)}
    result = {}
    for row in rows[5:25]:
        code = region_code(row.get(0))
        if code:
            result[code] = {"average_monthly": number(row.get(1), integer=True)}
    require_regions(result, "wages workbook")
    if national["average_monthly"] is None or any(row["average_monthly"] is None for row in result.values()):
        raise ValueError("wages workbook: suppressed regional wage")
    return {"period": "2026-Q2", "as_of": "2026-Q2", "national": national, "regions": result}


class KazakhstanBnsWages(Source):
    info = SourceInfo(
        id="kz_bns_wages", title="БНС: численность и заработная плата работников, II квартал 2026 года",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/en/industries/labor-and-income/stat-wags/publications/514654/",
        license=LICENSE,
        description="Среднемесячная номинальная заработная плата по регионам. Выпуск III квартала на дату фазы не опубликован, поэтому зарплата имеет собственную дату II квартала.",
        used_for=["Линза заработной платы", "Карточки регионов"],
    )

    def fetch(self, force=False):
        self.download(URL, "wages_2026_q2.xlsx", force=force, expect_binary=True)

    def process(self):
        return {"vintage": "БНС: заработная плата, II квартал 2026 года", "_files": ["wages_2026_q2.xlsx"],
                **wages_workbook(self.raw_dir / "wages_2026_q2.xlsx")}
