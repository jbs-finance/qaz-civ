"""Kazakhstan's 20 first-level units and legacy MacroRadar aliases.

The canonical identifier is the two-digit KATO top-level prefix.  The table is
copied from radars ``src/radars/regions.py`` (PR 58) so the map can consume the
public catalog while that catalog still contains its historical identifiers.
"""

from __future__ import annotations

REGIONS = (
    ("10", "abai", "Абайская область", "Абай облысы", "Abai Region"),
    ("11", "akmola", "Акмолинская область", "Ақмола облысы", "Akmola Region"),
    ("15", "aktobe", "Актюбинская область", "Ақтөбе облысы", "Aktobe Region"),
    ("19", "almaty-oblast", "Алматинская область", "Алматы облысы", "Almaty Region"),
    ("23", "atyrau", "Атырауская область", "Атырау облысы", "Atyrau Region"),
    ("27", "west-kazakhstan", "Западно-Казахстанская область", "Батыс Қазақстан облысы", "West Kazakhstan Region"),
    ("31", "zhambyl", "Жамбылская область", "Жамбыл облысы", "Zhambyl Region"),
    ("33", "zhetysu", "Область Жетісу", "Жетісу облысы", "Zhetysu Region"),
    ("35", "karaganda", "Карагандинская область", "Қарағанды облысы", "Karaganda Region"),
    ("39", "kostanay", "Костанайская область", "Қостанай облысы", "Kostanay Region"),
    ("43", "kyzylorda", "Кызылординская область", "Қызылорда облысы", "Kyzylorda Region"),
    ("47", "mangystau", "Мангистауская область", "Маңғыстау облысы", "Mangystau Region"),
    ("55", "pavlodar", "Павлодарская область", "Павлодар облысы", "Pavlodar Region"),
    ("59", "north-kazakhstan", "Северо-Казахстанская область", "Солтүстік Қазақстан облысы", "North Kazakhstan Region"),
    ("61", "turkistan", "Туркестанская область", "Түркістан облысы", "Turkistan Region"),
    ("62", "ulytau", "Область Ұлытау", "Ұлытау облысы", "Ulytau Region"),
    ("63", "east-kazakhstan", "Восточно-Казахстанская область", "Шығыс Қазақстан облысы", "East Kazakhstan Region"),
    ("71", "astana", "Астана", "Астана", "Astana"),
    ("75", "almaty-city", "Алматы", "Алматы", "Almaty"),
    ("79", "shymkent", "Шымкент", "Шымкент", "Shymkent"),
)

BY_KATO = {r[0]: r for r in REGIONS}
ALIASES = {r[1]: r[0] for r in REGIONS} | {
    "aqmola": "11", "almaty-obl": "19", "almaty": "75", "zko": "27",
    "sko": "59", "vko": "63", "turkestan": "61",
}


def kato(value: str | None) -> str | None:
    """Return KATO prefix for a canonical or historical public-catalog id."""
    return ALIASES.get((value or "").strip().lower())


def short_region_name(name: str) -> str:
    """Map label: the Kazakh name without «облысы» (owner's decision 30.11.2026), e.g. Ақтөбе, Батыс Қазақстан."""
    for row in REGIONS:
        if row[2] == name:
            return row[3].replace(" облысы", "")
    words = [w for w in name.split() if w.lower() not in {"область", "облысы"}]
    return " ".join(words) or name
