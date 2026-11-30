"""Kazakhstan City View demographics with honest regional context.

The BNS age table covers the 20 first-level regions. It does not contain a
city breakdown, so the city map deliberately contains every city id with a
``None`` value. Keeping those null rows is part of the public contract: a
consumer must never inherit the region's values into a city.
"""

from __future__ import annotations

import json
from pathlib import Path

from ..core.kz_regions import BY_KATO
from ..core.paths import WEB_DATA
from ..core.store import load_interim_payload, write_web

REQUIRES = ["kz_census2021", "cities.json"]
PRODUCES = ["citizens.json"]

AGE_KEYS = ("child", "young", "midlife", "elder")
AGE_LABELS = {
    "child": "от 0 до 14 лет",
    "young": "от 15 до 29 лет",
    "midlife": "от 30 до 64 лет",
    "elder": "65 лет и старше",
}


def _city_nulls(cities: list[dict]) -> dict[str, None]:
    ids = [city.get("id") for city in cities]
    if any(not isinstance(city_id, str) or not city_id for city_id in ids):
        raise ValueError("cities.json: every Kazakhstan city needs a non-empty string id")
    if len(ids) != len(set(ids)):
        raise ValueError("cities.json: duplicate city id")
    return dict.fromkeys(ids)


def _groups(age: dict) -> dict[str, list[dict]]:
    return {"age": [
        {"key": key, "label": AGE_LABELS[key], "icon": f"c-{key}", "ranges": age["groups"][key]}
        for key in AGE_KEYS
    ]}


def build() -> None:
    cities = json.loads((WEB_DATA / "cities.json").read_text())
    payload = load_interim_payload("kz_census2021")
    census = payload.get("data", payload)
    census2021 = census["census2021"]
    age = census["age_groups"]
    if set(age["regions"]) != set(BY_KATO):
        raise ValueError("kz_census2021: age groups must cover the 20 canonical KATO regions")

    city_reason = (
        "Возрастная структура опубликована только по регионам. "
        "Городские значения не рассчитываются из региональных."
    )
    write_web("citizens.json", {
        "version": 1,
        "country": "kz",
        "vintage": f"БНС: возрастные группы на начало {age['year']} года",
        "year": age["year"],
        "sources": ["kz_census2021"],
        "available": True,
        "scope": "regional",
        "reason": city_reason,
        "census_reason": census2021["reason"],
        "attempts": census2021["attempts"],
        "note": age["note"] + " " + city_reason,
        "rows": {"age": "Жители региона по возрасту"},
        "groups": _groups(age),
        "national": {"age": age["national"], "specialists": []},
        "states": {
            code: {"age": age["regions"][code], "context": "regional"}
            for code in BY_KATO
        },
        "cities": _city_nulls(cities),
    })


def _age_errors(label: str, row: object) -> list[str]:
    if not isinstance(row, dict):
        return [f"{label}: возрастная строка не является объектом"]
    errors = []
    total = row.get("total")
    counts, shares = row.get("counts"), row.get("shares")
    if not isinstance(total, int) or isinstance(total, bool) or total <= 0:
        errors.append(f"{label}: total должен быть положительным целым")
    if not isinstance(counts, dict) or list(counts) != list(AGE_KEYS):
        errors.append(f"{label}: counts должен содержать четыре возрастные группы по порядку")
    elif any(not isinstance(value, int) or isinstance(value, bool) or value < 0 for value in counts.values()):
        errors.append(f"{label}: counts содержит нецелое или отрицательное значение")
    elif isinstance(total, int) and sum(counts.values()) != total:
        errors.append(f"{label}: сумма возрастных групп не равна total")
    if not isinstance(shares, dict) or list(shares) != list(AGE_KEYS):
        errors.append(f"{label}: shares должен содержать четыре возрастные группы по порядку")
    elif any(not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 1
             for value in shares.values()):
        errors.append(f"{label}: shares содержит значение вне диапазона от 0 до 1")
    elif isinstance(total, int) and total > 0 and isinstance(counts, dict) and list(counts) == list(AGE_KEYS):
        for key in AGE_KEYS:
            if abs(shares[key] - counts[key] / total) > 0.000001:
                errors.append(f"{label}: shares.{key} не соответствует counts / total")
                break
    return errors


def _source_warnings(web_dir: Path, sources: object) -> list[tuple[str, str]]:
    path = web_dir / "sources.json"
    if not path.exists() or not isinstance(sources, list):
        return []
    try:
        known = {row.get("id") for row in json.loads(path.read_text()) if isinstance(row, dict)}
    except (ValueError, TypeError, AttributeError):
        return []
    missing = sorted(set(sources) - known)
    return [("WARN", f"citizens.json: источники отсутствуют в sources.json: {missing}")] if missing else []


def check(web_dir: Path) -> list[tuple[str, str]]:
    web_dir = Path(web_dir)
    path = web_dir / "citizens.json"
    if not path.exists():
        return [("NOTE", "citizens.json: не построен")]
    try:
        doc = json.loads(path.read_text())
    except ValueError as exc:
        return [("FAIL", f"citizens.json: неверный JSON ({exc})")]
    if not isinstance(doc, dict):
        return [("FAIL", "citizens.json: верхний уровень должен быть объектом")]
    if doc.get("country") != "kz":
        return [("NOTE", "citizens.json: не казахстанский файл")]

    out: list[tuple[str, str]] = []
    bad = lambda message: out.append(("FAIL", f"citizens.json: {message}"))
    required = ("version", "vintage", "year", "sources", "available", "scope", "reason",
                "groups", "national", "states", "cities")
    for key in required:
        if key not in doc:
            bad(f"отсутствует ключ {key!r}")
    if out:
        return out
    if doc["version"] != 1:
        bad(f"version {doc['version']!r} вместо 1")
    if doc["available"] is not True or doc["scope"] != "regional":
        bad("требуется доступное региональное покрытие возраста")
    if doc["sources"] != ["kz_census2021"]:
        bad("sources должен ссылаться только на kz_census2021")
    if not isinstance(doc["reason"], str) or not doc["reason"].strip():
        bad("причина отсутствия городских значений обязательна")

    groups = doc["groups"] if isinstance(doc["groups"], dict) else {}
    age_groups = groups.get("age") if isinstance(groups.get("age"), list) else []
    if [group.get("key") for group in age_groups if isinstance(group, dict)] != list(AGE_KEYS):
        bad("groups.age не соответствует четырём опубликованным группам")
    elif any(not group.get("label") or not group.get("ranges") for group in age_groups):
        bad("каждой группе возраста нужны label и ranges")

    national = doc["national"] if isinstance(doc["national"], dict) else {}
    for message in _age_errors("national.age", national.get("age")):
        bad(message)
    states = doc["states"] if isinstance(doc["states"], dict) else {}
    if set(states) != set(BY_KATO):
        bad("states должен содержать ровно 20 канонических кодов КАТО")
    else:
        for code in BY_KATO:
            state = states[code]
            if not isinstance(state, dict) or state.get("context") != "regional":
                bad(f"states.{code}: context должен быть regional")
                continue
            for message in _age_errors(f"states.{code}.age", state.get("age")):
                bad(message)

    cities = doc["cities"] if isinstance(doc["cities"], dict) else {}
    cities_path = web_dir / "cities.json"
    if cities_path.exists():
        try:
            city_rows = json.loads(cities_path.read_text())
            ids = {row.get("id") for row in city_rows if isinstance(row, dict)}
        except (ValueError, TypeError, AttributeError):
            ids = None
        if ids is not None and set(cities) != ids:
            bad("cities должен содержать полный набор идентификаторов cities.json")
    if any(value is not None for value in cities.values()):
        bad("все городские строки должны быть null без городской выгрузки")
    out.extend(_source_warnings(web_dir, doc["sources"]))
    if any(level == "FAIL" for level, _ in out):
        return out[:50]
    out.append(("PASS", f"citizens.json: возраст для 20 регионов; {len(cities)} городских строк оставлены null"))
    return out
