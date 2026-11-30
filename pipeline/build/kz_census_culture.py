"""Attach honest 2021 census profiles and categorical lenses to KZ regions."""

from __future__ import annotations


SOURCE = "kz_census2021_religion"
UNAVAILABLE_CODES = {"10", "19", "33", "35", "62", "63"}
RELIGION_CATEGORIES = [
    ("islam", "Ислам", "Islam", "#3f8f6b"),
    ("christian", "Христианство", "Christianity", "#6d78b8"),
    ("judaism", "Иудаизм", "Judaism", "#caa94a"),
    ("buddhism", "Буддизм", "Buddhism", "#d88645"),
    ("other", "Другое", "Other", "#8d739c"),
    ("refused", "Отказались указать", "Refused to state", "#777d85"),
    ("nonbeliever", "Неверующие", "Nonbelievers", "#a7a7a7"),
]
ETHNICITY_CATEGORIES = [
    ("kazakh", "Казахи", "Kazakhs", "#39a57a"),
    ("russian", "Русские", "Russians", "#557fc1"),
    ("uzbek", "Узбеки", "Uzbeks", "#d4943e"),
    ("ukrainian", "Украинцы", "Ukrainians", "#d5bd45"),
    ("uyghur", "Уйгуры", "Uyghurs", "#a06ab5"),
    ("german", "Немцы", "Germans", "#7892a8"),
    ("tatar", "Татары", "Tatars", "#c26c6c"),
    ("azerbaijani", "Азербайджанцы", "Azerbaijanis", "#4f9e9b"),
    ("korean", "Корейцы", "Koreans", "#b37852"),
    ("turk", "Турки", "Turks", "#9a8e45"),
    ("dungan", "Дунгане", "Dungans", "#4e9f61"),
    ("belarusian", "Белорусы", "Belarusians", "#829bc9"),
    ("tajik", "Таджики", "Tajiks", "#be7950"),
    ("kurd", "Курды", "Kurds", "#a96d8d"),
    ("polish", "Поляки", "Poles", "#d16b73"),
    ("kyrgyz", "Кыргызы", "Kyrgyz", "#70a64c"),
    ("chechen", "Чеченцы", "Chechens", "#6f8a55"),
    ("other_or_unspecified", "Другие или не указавшие", "Other or unspecified", "#8b8b91"),
]


def _profile(source: dict, code: str, key: str) -> dict | None:
    row = source[key].get(code)
    if row is None:
        return None
    return {
        "year": source["year"],
        "total": row["total"],
        "groups": row["groups"],
        "dominant": row["dominant"],
        "pdf_page": row["pdf_page"],
        "source": SOURCE,
    }


def attach_profiles(states: list[dict], source: dict) -> None:
    """Add exact current-region rows; never split a pre-reform source aggregate."""
    for state in states:
        code = state["fips"]
        state["religion"] = _profile(source, code, "religion")
        state["culture"] = _profile(source, code, "ethnicity")
        state["census2021_profile_reason"] = (
            source["boundary_note"] if code in UNAVAILABLE_CODES else None
        )
        if state["religion"] is not None:
            state.setdefault("source_refs", {})["religion"] = [SOURCE, "2021"]
            state["source_refs"]["culture"] = [SOURCE, "2021"]


def _categories(rows):
    return [{"id": key, "name": ru, "name_ru": ru, "name_en": en, "color": color}
            for key, ru, en, color in rows]


def categorical_lenses(world: dict, states: list[dict], source: dict) -> list[dict]:
    specs = [
        ("faith_tradition", "faith", "Вероисповедание", "Religion", "religion", RELIGION_CATEGORIES, "🕍"),
        ("culture_group", "culture", "Национальный состав", "Ethnic composition", "culture", ETHNICITY_CATEGORIES, "👥"),
    ]
    lenses = []
    for lens_id, group_id, name_ru, name_en, field, category_rows, emoji in specs:
        categories = _categories(category_rows)
        category_index = {row["id"]: index for index, row in enumerate(categories)}
        values = [None] * len(world["owner"])
        for cell, owner in enumerate(world["owner"]):
            if owner < 0 or owner >= len(states):
                continue
            profile = states[owner].get(field)
            if profile is not None:
                values[cell] = category_index[profile["dominant"]]
        lenses.append({
            "id": lens_id,
            "group": group_id,
            "name": name_ru,
            "name_ru": name_ru,
            "name_en": name_en,
            "icon": "l-faith-tradition" if field == "religion" else "y-culture",
            "emoji": emoji,
            "unit": "наибольшая опубликованная группа",
            "format": "category",
            "scale": "linear",
            "domain": [0, len(categories) - 1],
            "categories": categories,
            "ramp": [row["color"] for row in categories],
            "higher_is": "neutral",
            "source": SOURCE,
            "description": ("Наибольшая группа по числу ответов переписи 2021 года. Значение не публикуется для "
                            "шести нынешних областей, границы которых не совпадают с географией таблицы."),
            "note": source["boundary_note"],
            "values": values,
        })
    return lenses
