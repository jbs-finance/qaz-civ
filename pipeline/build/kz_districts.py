"""Kazakhstan City View districts with regional, never inherited, LQ data."""

from __future__ import annotations

import json
from pathlib import Path

from ..core.kz_regions import BY_KATO
from ..core.paths import WEB_DATA
from ..core.store import load_interim_payload, write_web
from .kz_specialization import GROUP_KEYS, national_row_errors, state_row_errors

REQUIRES = ["kz_employment", "cities.json", "specialization.json"]
PRODUCES = ["districts.json"]

CITY_REASON = (
    "Выгрузка БНС даёт занятость по ОКЭД для регионов, но не для городов. "
    "Городские районы специализации не получают региональное значение."
)
RULE_TEXT = (
    "Региональные коэффициенты локализации опубликованы в specialization.json. "
    "Городские районы специализации не переносят региональное значение на город."
)


def _city_nulls(cities: list[dict]) -> dict[str, None]:
    ids = [city.get("id") for city in cities]
    if any(not isinstance(city_id, str) or not city_id for city_id in ids):
        raise ValueError("cities.json: every Kazakhstan city needs a non-empty string id")
    if len(ids) != len(set(ids)):
        raise ValueError("cities.json: duplicate city id")
    return dict.fromkeys(ids)


def build() -> None:
    cities = json.loads((WEB_DATA / "cities.json").read_text())
    employment = load_interim_payload("kz_employment")
    specialization = json.loads((WEB_DATA / "specialization.json").read_text())
    if specialization.get("country") != "kz" or specialization.get("scope") != "regional":
        raise ValueError("specialization.json: Kazakhstan regional output required")
    if set(specialization.get("states", {})) != set(BY_KATO):
        raise ValueError("specialization.json: expected the 20 canonical KATO regions")
    write_web("districts.json", {
        "version": 1,
        "country": "kz",
        "vintage": employment.get("vintage"),
        "period": specialization.get("period"),
        "sources": list(specialization["sources"]),
        "available": True,
        "scope": "regional",
        "reason": CITY_REASON,
        "rule": RULE_TEXT,
        "catalog": specialization["catalog"],
        "national": specialization["national"],
        "states": specialization["states"],
        "cities": _city_nulls(cities),
        "counties": {},
    })


def _source_warnings(web_dir: Path, sources: object) -> list[tuple[str, str]]:
    path = web_dir / "sources.json"
    if not path.exists() or not isinstance(sources, list):
        return []
    try:
        known = {row.get("id") for row in json.loads(path.read_text()) if isinstance(row, dict)}
    except (ValueError, TypeError, AttributeError):
        return []
    missing = sorted(set(sources) - known)
    return [("WARN", f"districts.json: источники отсутствуют в sources.json: {missing}")] if missing else []


def check(web_dir: Path) -> list[tuple[str, str]]:
    web_dir = Path(web_dir)
    path = web_dir / "districts.json"
    if not path.exists():
        return [("NOTE", "districts.json: не построен")]
    try:
        doc = json.loads(path.read_text())
    except ValueError as exc:
        return [("FAIL", f"districts.json: неверный JSON ({exc})")]
    if not isinstance(doc, dict):
        return [("FAIL", "districts.json: верхний уровень должен быть объектом")]
    if doc.get("country") != "kz":
        return [("NOTE", "districts.json: не казахстанский файл")]

    out: list[tuple[str, str]] = []
    bad = lambda message: out.append(("FAIL", f"districts.json: {message}"))
    required = ("version", "vintage", "sources", "available", "scope", "reason",
                "rule", "catalog", "national", "states", "cities", "counties")
    for key in required:
        if key not in doc:
            bad(f"отсутствует ключ {key!r}")
    if out:
        return out
    if doc["version"] != 1:
        bad(f"version {doc['version']!r} вместо 1")
    if doc["available"] is not True or doc["scope"] != "regional":
        bad("требуется доступное региональное покрытие")
    if doc["sources"] != ["kz_employment"]:
        bad("sources должен ссылаться только на kz_employment")
    if not isinstance(doc["reason"], str) or not doc["reason"].strip():
        bad("причина отсутствия городских значений обязательна")
    if not isinstance(doc["rule"], str) or "specialization.json" not in doc["rule"]:
        bad("rule должен указывать канонический расчёт specialization.json")
    if not isinstance(doc["catalog"], list) or [row.get("id") for row in doc["catalog"] if isinstance(row, dict)] != list(GROUP_KEYS):
        bad("catalog не соответствует четырём группам ОКЭД")
    if doc["counties"] != {}:
        bad("counties должен быть пустым без районной выгрузки ОКЭД")

    national = doc["national"] if isinstance(doc["national"], dict) else {}
    for message in national_row_errors("national", national):
        bad(message)
    states = doc["states"] if isinstance(doc["states"], dict) else {}
    if set(states) != set(BY_KATO):
        bad("states должен содержать ровно 20 канонических кодов КАТО")
    else:
        for code in BY_KATO:
            for message in state_row_errors(f"states.{code}", states[code], national):
                bad(message)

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

    specialization_path = web_dir / "specialization.json"
    if specialization_path.exists():
        try:
            specialization = json.loads(specialization_path.read_text())
        except ValueError:
            specialization = None
        if isinstance(specialization, dict):
            for key in ("sources", "catalog", "national", "states", "cities"):
                if doc.get(key) != specialization.get(key):
                    bad(f"{key} расходится с specialization.json")
    out.extend(_source_warnings(web_dir, doc["sources"]))
    if any(level == "FAIL" for level, _ in out):
        return out[:50]
    out.append(("PASS", f"districts.json: специализация 20 регионов; {len(cities)} городских строк оставлены null"))
    return out
