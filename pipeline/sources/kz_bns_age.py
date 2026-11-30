"""BNS population by age group and region at the start of 2026."""

from ..core.source import Source, SourceInfo
from ..core.xlsx import workbook_rows
from ..core.kz_regions import BY_KATO
from ._kz_bns_common import LICENSE, number, require_regions

URL = "https://stat.gov.kz/api/iblock/element/511299/file/en/"


def age_workbook(path):
    rows = workbook_rows(path).get("Total", [])
    result = {}
    # In the 2026 block: total=393; age bands start at 394. Top-level KATO rows use XX0000000.
    for row in rows[4:]:
        kato = str(row.get(0) or "").strip()
        code = kato[:2]
        if len(kato) == 9 and kato[2:] == "0000000" and code in BY_KATO:
            total = number(row.get(393), integer=True)
            bands = [number(row.get(c), integer=True) for c in range(394, 416)]
            if any(value is None for value in bands):
                raise ValueError(f"age workbook: suppressed age band for {code}")
            groups = {
                "age_0_14": sum(bands[0:4]),
                "age_15_24": sum(bands[4:6]),
                "age_25_64": sum(bands[6:14]),
                "age_65_plus": sum(bands[14:22]),
            }
            if total is None or sum(groups.values()) != total:
                raise ValueError(f"age workbook: age bands do not sum for {code}")
            result[code] = {"total": total, **groups,
                            "shares": {key: round(value / total, 6) for key, value in groups.items()}}
    require_regions(result, "age workbook")
    return {"period": "2026", "as_of": "2026-01-01", "regions": result}


class KazakhstanBnsAge(Source):
    info = SourceInfo(
        id="kz_bns_age", title="БНС: численность населения по возрастным группам",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/en/industries/social-statistics/demography/dynamic-tables/",
        license=LICENSE,
        description="Возрастная структура населения регионов на начало 2026 года из динамической XLSX таблицы. Группы проекта получены суммированием опубликованных пятилетних возрастных интервалов.",
        used_for=["Возрастная структура в карточках регионов", "Линза доли населения 65 лет и старше"],
    )

    def fetch(self, force=False):
        self.download(URL, "population_age_groups_2026.xlsx", force=force, expect_binary=True)

    def process(self):
        return {"vintage": "БНС: население по возрастным группам на начало 2026 года",
                "_files": ["population_age_groups_2026.xlsx"],
                **age_workbook(self.raw_dir / "population_age_groups_2026.xlsx")}
