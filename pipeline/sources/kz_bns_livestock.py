"""BNS livestock headcounts by region as of 1 October 2026."""

from __future__ import annotations

from ..core.source import Source, SourceInfo
from ..core.xlsx import workbook_rows
from ..core.kz_regions import BY_KATO
from ._kz_bns_common import LICENSE, norm, number, require_regions


URL = "https://stat.gov.kz/api/iblock/element/348831/file/ru/"
FILE = "livestock_2026-10-01.xlsx"
SHEET = "8"
PUBLICATION = (
    "https://stat.gov.kz/ru/industries/businessstatistics/"
    "stat-forrest-village-hunt-fish/publications/348834/"
)

REGION_NAMES = {
    "абай": "10", "акмолинская": "11", "актюбинская": "15", "алматинская": "19",
    "атырауская": "23", "западно-казахстанская": "27", "жамбылская": "31",
    "жетісу": "33", "карагандинская": "35", "костанайская": "39",
    "кызылординская": "43", "мангистауская": "47", "павлодарская": "55",
    "северо-казахстанская": "59", "туркестанская": "61", "ұлытау": "62",
    "восточно-казахстанская": "63", "г. астана": "71", "г. алматы": "75",
    "г. шымкент": "79",
}

# Start rows in the publisher's sheet.  Column 13 is "all categories of farms, 2026".
SECTIONS = {
    "cattle": (7, 28),
    "sheep": (141, 162),
    "goats": (168, 189),
    "horses": (222, 243),
    "camels": (249, 268),
}


def _section(rows, start: int, end: int, label: str):
    national = number(rows[start].get(13), integer=True)
    values = {}
    for row in rows[start + 1:end]:
        code = REGION_NAMES.get(norm(row.get(0)))
        if code:
            values[code] = number(row.get(13), integer=True)
    if national is None:
        raise ValueError(f"livestock workbook: missing national {label} total")
    if sum(value for value in values.values() if value is not None) != national:
        raise ValueError(f"livestock workbook: {label} regional sum does not match national total")
    return national, values


def livestock_workbook(path):
    rows = workbook_rows(path).get(SHEET, [])
    if len(rows) < 294 or "1 октября 2026" not in str(rows[1].get(0, "")):
        raise ValueError("livestock workbook: expected sheet 8 as of 1 October 2026")
    parts = {key: _section(rows, *span, key) for key, span in SECTIONS.items()}
    regions = {}
    for code in BY_KATO:
        sheep = parts["sheep"][1].get(code)
        goats = parts["goats"][1].get(code)
        regions[code] = {
            "cattle": parts["cattle"][1].get(code),
            "sheep_goats": sheep + goats if sheep is not None and goats is not None else None,
            "horses": parts["horses"][1].get(code),
            "camels": parts["camels"][1].get(code),
        }
    require_regions(regions, "livestock workbook")
    national = {
        "cattle": parts["cattle"][0],
        "sheep_goats": parts["sheep"][0] + parts["goats"][0],
        "horses": parts["horses"][0],
        "camels": parts["camels"][0],
    }
    for key, expected in national.items():
        actual = sum(row[key] for row in regions.values() if row[key] is not None)
        if actual != expected:
            raise ValueError(f"livestock workbook: {key} total {actual} != {expected}")
    return {
        "period": "2026-10-01", "as_of": "2026-10-01", "unit": "голов",
        "table": "8. Численность скота и птицы", "national": national, "regions": regions,
    }


class KazakhstanBnsLivestock(Source):
    info = SourceInfo(
        id="kz_bns_livestock", title="БНС: численность скота и птицы по регионам",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage=PUBLICATION,
        license=LICENSE,
        description=(
            "Поголовье крупного рогатого скота, овец и коз, лошадей и верблюдов "
            "во всех категориях хозяйств по регионам на 1 октября 2026 года."
        ),
        used_for=["Поголовье в карточках регионов", "Скот на гексах пастбищ и степи"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force, expect_binary=True)

    def process(self):
        return {
            "vintage": "БНС: численность скота и птицы на 1 октября 2026 года",
            "_files": [FILE],
            **livestock_workbook(self.raw_dir / FILE),
        }
