"""Kazakhstan city-district contract; BNS employment is regional, not city-level."""
from __future__ import annotations
import json
from pathlib import Path
from ..core.paths import WEB_DATA
from ..core.store import load_interim_payload, write_web

REQUIRES = ["kz_employment", "cities.json", "specialization.json"]
PRODUCES = ["districts.json"]

def build():
    cities = json.loads((WEB_DATA / "cities.json").read_text())
    employment = load_interim_payload("kz_employment")
    specialization = json.loads((WEB_DATA / "specialization.json").read_text())
    write_web("districts.json", {"version": 1, "country": "kz", "vintage": employment.get("vintage"),
        "sources": ["kz_employment"], "available": True, "scope": "regional",
        "reason": "Выгрузка БНС даёт занятость по ОКЭД для регионов, но не для городов.",
        "rule": "Региональные коэффициенты локализации опубликованы в specialization.json. Городские районы-специализации не переносят региональное значение на город.",
        "catalog": specialization["catalog"], "national": specialization["national"],
        "states": specialization["states"], "cities": {c["id"]: None for c in cities}, "counties": {}})

def check(web_dir: Path):
    p = Path(web_dir) / "districts.json"
    if not p.exists(): return [("NOTE", "districts.json: не построен")]
    try: d = json.loads(p.read_text())
    except ValueError as exc: return [("FAIL", f"districts.json: неверный JSON ({exc})")]
    if d.get("country") != "kz": return [("NOTE", "districts.json: не казахстанский файл")]
    if d.get("available") is not True or d.get("scope") != "regional" or len(d.get("states", {})) != 20:
        return [("FAIL", "districts.json: неверное региональное покрытие")]
    if any(value is not None for value in d.get("cities", {}).values()):
        return [("FAIL", "districts.json: региональная занятость выдана за городскую")]
    cities_path = Path(web_dir) / "cities.json"
    if cities_path.exists():
        ids = {row.get("id") for row in json.loads(cities_path.read_text())}
        if set(d.get("cities", {})) != ids:
            return [("FAIL", "districts.json: неполный набор городских null строк")]
    return [("PASS", "districts.json: специализация 20 регионов; городские строки оставлены null")]
