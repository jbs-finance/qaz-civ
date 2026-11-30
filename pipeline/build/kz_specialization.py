"""Regional employment specialisation from the BNS activity workbook."""

from __future__ import annotations

import json
from pathlib import Path

from ..core.kz_regions import BY_KATO
from ..core.paths import WEB_DATA
from ..core.store import load_interim_payload, write_web

REQUIRES = ["kz_employment", "cities.json", "states.json"]
PRODUCES = ["specialization.json"]

GROUPS = {
    "food": "Еда (A)",
    "production": "Производство (B..F)",
    "science": "Наука (M,P)",
    "culture": "Культура (R)",
}
GROUP_KEYS = tuple(GROUPS)
RULE_TEXT = (
    "LQ = доля занятых группы ОКЭД в регионе, делённая на долю той же группы "
    "по Казахстану. Специализация региона: группа с наибольшим LQ, если LQ не меньше 1."
)
CITY_REASON = (
    "Выгрузка БНС даёт занятость по ОКЭД для регионов, но не для городов. "
    "Региональное значение не переносится на город."
)


def location_quotient(employed: int | None, total: int | None,
                      national_employed: int | None, national_total: int | None) -> float | None:
    """Return a location quotient, or None when either published share is unavailable."""
    if employed is None or national_employed is None or not total or not national_total or national_employed <= 0:
        return None
    return (employed / total) / (national_employed / national_total)


def group_metrics(values: dict, national: dict, key: str) -> dict:
    employed = values.get(key)
    share = employed / values["total"] if employed is not None and values.get("total") else None
    lq = location_quotient(employed, values.get("total"), national.get(key), national.get("total"))
    return {
        "employed": employed,
        "share": round(share, 6) if share is not None else None,
        "lq": round(lq, 3) if lq is not None else None,
    }


def regional_row(values: dict, national: dict) -> dict:
    groups = {key: group_metrics(values, national, key) for key in GROUP_KEYS}
    top = sorted(
        ({"key": key, **value} for key, value in groups.items() if value["lq"] is not None),
        key=lambda row: (-row["lq"], row["key"]),
    )
    return {
        "employed": values.get("total"),
        "groups": groups,
        "specialization": top[0]["key"] if top and top[0]["lq"] >= 1.0 else None,
        "top": top,
    }


def _city_nulls(cities: list[dict]) -> dict[str, None]:
    ids = [city.get("id") for city in cities]
    if any(not isinstance(city_id, str) or not city_id for city_id in ids):
        raise ValueError("cities.json: every Kazakhstan city needs a non-empty string id")
    if len(ids) != len(set(ids)):
        raise ValueError("cities.json: duplicate city id")
    return dict.fromkeys(ids)


def build() -> None:
    payload = load_interim_payload("kz_employment")
    source = payload.get("data", payload)
    cities = json.loads((WEB_DATA / "cities.json").read_text())
    states = json.loads((WEB_DATA / "states.json").read_text())
    employment = source["employment"]
    national = employment["national"]
    state_codes = [state.get("fips") for state in states]
    if len(state_codes) != len(set(state_codes)) or set(state_codes) != set(BY_KATO):
        raise ValueError("states.json: expected the 20 canonical KATO regions exactly once")
    if set(employment["regions"]) != set(BY_KATO):
        raise ValueError("kz_employment: expected the 20 canonical KATO regions")

    national_groups = {key: group_metrics(national, national, key) for key in GROUP_KEYS}
    write_web("specialization.json", {
        "version": 1,
        "country": "kz",
        "vintage": payload.get("vintage"),
        "period": employment["period"],
        "sources": ["kz_employment"],
        "available": True,
        "scope": "regional",
        "reason": CITY_REASON,
        "catalog": [{"id": key, "name": GROUPS[key]} for key in GROUP_KEYS],
        "rule": RULE_TEXT,
        "national": {"employed": national["total"], "groups": national_groups},
        "states": {code: regional_row(employment["regions"][code], national) for code in state_codes},
        "cities": _city_nulls(cities),
    })


def state_row_errors(label: str, row: object, national: dict | None = None) -> list[str]:
    if not isinstance(row, dict):
        return [f"{label}: строка не является объектом"]
    errors = []
    employed, groups = row.get("employed"), row.get("groups")
    if not isinstance(employed, int) or isinstance(employed, bool) or employed <= 0:
        errors.append(f"{label}: employed должен быть положительным целым")
    if not isinstance(groups, dict) or list(groups) != list(GROUP_KEYS):
        return errors + [f"{label}: groups не соответствует четырём группам ОКЭД"]
    for key in GROUP_KEYS:
        value = groups[key]
        if not isinstance(value, dict) or set(value) != {"employed", "share", "lq"}:
            errors.append(f"{label}.groups.{key}: неверная форма")
            continue
        jobs, share, lq = value["employed"], value["share"], value["lq"]
        if jobs is not None and (not isinstance(jobs, int) or isinstance(jobs, bool) or jobs < 0):
            errors.append(f"{label}.groups.{key}: employed должен быть целым или null")
        if share is not None and (not isinstance(share, (int, float)) or isinstance(share, bool) or not 0 <= share <= 1):
            errors.append(f"{label}.groups.{key}: share вне диапазона от 0 до 1")
        if lq is not None and (not isinstance(lq, (int, float)) or isinstance(lq, bool) or lq < 0):
            errors.append(f"{label}.groups.{key}: lq должен быть неотрицательным или null")
        if isinstance(employed, int) and employed > 0 and isinstance(jobs, int):
            if share is None or abs(share - jobs / employed) > 0.000001:
                errors.append(f"{label}.groups.{key}: share не соответствует employed / total")
        if national and isinstance(national.get("employed"), int):
            nat = national.get("groups", {}).get(key)
            national_jobs = nat.get("employed") if isinstance(nat, dict) else nat
            expected = location_quotient(jobs, employed, national_jobs, national["employed"])
            if expected is None:
                if lq is not None:
                    errors.append(f"{label}.groups.{key}: lq должен быть null")
            elif lq is None or abs(lq - round(expected, 3)) > 0.000001:
                errors.append(f"{label}.groups.{key}: lq не соответствует опубликованным долям")
    return errors


def national_row_errors(label: str, row: object) -> list[str]:
    """Validate both the original count map and the richer reference-shaped map."""
    if not isinstance(row, dict):
        return [f"{label}: строка не является объектом"]
    errors = []
    employed, groups = row.get("employed"), row.get("groups")
    if not isinstance(employed, int) or isinstance(employed, bool) or employed <= 0:
        errors.append(f"{label}: employed должен быть положительным целым")
    if not isinstance(groups, dict) or list(groups) != list(GROUP_KEYS):
        return errors + [f"{label}: groups не соответствует четырём группам ОКЭД"]
    for key, value in groups.items():
        jobs = value.get("employed") if isinstance(value, dict) else value
        if jobs is not None and (not isinstance(jobs, int) or isinstance(jobs, bool) or jobs < 0):
            errors.append(f"{label}.groups.{key}: employed должен быть целым или null")
        if isinstance(value, dict):
            if set(value) != {"employed", "share", "lq"}:
                errors.append(f"{label}.groups.{key}: неверная форма")
            elif jobs is not None:
                expected_share = jobs / employed if employed else None
                share, lq = value["share"], value["lq"]
                if not isinstance(share, (int, float)) or isinstance(share, bool) \
                        or expected_share is None or abs(share - expected_share) > 0.000001:
                    errors.append(f"{label}.groups.{key}: share не соответствует employed / total")
                if not isinstance(lq, (int, float)) or isinstance(lq, bool) or lq != 1.0:
                    errors.append(f"{label}.groups.{key}.lq должен быть равен 1")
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
    return [("WARN", f"specialization.json: источники отсутствуют в sources.json: {missing}")] if missing else []


def check(web_dir: Path) -> list[tuple[str, str]]:
    web_dir = Path(web_dir)
    path = web_dir / "specialization.json"
    if not path.exists():
        return [("NOTE", "specialization.json: не построен")]
    try:
        doc = json.loads(path.read_text())
    except ValueError as exc:
        return [("FAIL", f"specialization.json: неверный JSON ({exc})")]
    if not isinstance(doc, dict):
        return [("FAIL", "specialization.json: верхний уровень должен быть объектом")]
    if doc.get("country") != "kz":
        return [("NOTE", "specialization.json: не казахстанский файл")]

    out: list[tuple[str, str]] = []
    bad = lambda message: out.append(("FAIL", f"specialization.json: {message}"))
    required = ("version", "vintage", "period", "sources", "available",
                "catalog", "rule", "national", "states", "cities")
    for key in required:
        if key not in doc:
            bad(f"отсутствует ключ {key!r}")
    if out:
        return out
    if doc["version"] != 1:
        bad(f"version {doc['version']!r} вместо 1")
    if doc["available"] is not True or doc.get("scope", "regional") != "regional":
        bad("требуется доступное региональное покрытие")
    if doc["sources"] != ["kz_employment"]:
        bad("sources должен ссылаться только на kz_employment")
    if "reason" in doc and (not isinstance(doc["reason"], str) or not doc["reason"].strip()):
        bad("причина отсутствия городских значений обязательна")
    if not isinstance(doc["catalog"], list) or [row.get("id") for row in doc["catalog"] if isinstance(row, dict)] != list(GROUP_KEYS):
        bad("catalog не соответствует четырём группам ОКЭД")
    if not isinstance(doc["rule"], str) or "LQ" not in doc["rule"]:
        bad("rule должен публиковать правило LQ")

    national = doc["national"] if isinstance(doc["national"], dict) else {}
    for message in national_row_errors("national", national):
        bad(message)
    if isinstance(national.get("groups"), dict):
        for key, value in national["groups"].items():
            if isinstance(value, dict) and value.get("employed") is not None and value.get("lq") != 1.0:
                bad(f"national.groups.{key}.lq должен быть равен 1")

    states = doc["states"] if isinstance(doc["states"], dict) else {}
    if set(states) != set(BY_KATO):
        bad("states должен содержать ровно 20 канонических кодов КАТО")
    else:
        for code in BY_KATO:
            row = states[code]
            for message in state_row_errors(f"states.{code}", row, national):
                bad(message)
            if isinstance(row, dict):
                top = row.get("top")
                groups = row.get("groups", {})
                expected_top = [item[0] for item in sorted(
                    ((key, value.get("lq")) for key, value in groups.items()
                     if isinstance(value, dict) and isinstance(value.get("lq"), (int, float))
                     and not isinstance(value.get("lq"), bool)),
                    key=lambda item: (-item[1], item[0]),
                )] if isinstance(groups, dict) else []
                if not isinstance(top, list) or any(not isinstance(item, dict) for item in top) \
                        or [item.get("key") for item in top] != expected_top:
                    bad(f"states.{code}.top не отсортирован по LQ")
                else:
                    expected = top[0]["key"] if top and top[0].get("lq", 0) >= 1 else None
                    if row.get("specialization") != expected:
                        bad(f"states.{code}.specialization не соответствует максимальному LQ")

    cities = doc["cities"] if isinstance(doc["cities"], dict) else {}
    cities_path = web_dir / "cities.json"
    if cities_path.exists():
        try:
            ids = {row.get("id") for row in json.loads(cities_path.read_text()) if isinstance(row, dict)}
        except (ValueError, TypeError, AttributeError):
            ids = None
        if ids is not None and set(cities) != ids:
            bad("cities должен содержать полный набор идентификаторов cities.json")
    if any(value is not None for value in cities.values()):
        bad("все городские строки должны быть null без городской выгрузки")
    out.extend(_source_warnings(web_dir, doc["sources"]))
    if any(level == "FAIL" for level, _ in out):
        return out[:50]
    out.append(("PASS", f"specialization.json: LQ для 20 регионов; {len(cities)} городских строк оставлены null"))
    return out
