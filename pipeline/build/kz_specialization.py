"""Publish the documented absence of regional employment specialisation."""
from __future__ import annotations
from pathlib import Path
import json
from ..core.store import load_interim_payload, write_web
from ..core.paths import WEB_DATA

REQUIRES = ["kz_employment", "cities.json", "states.json"]
PRODUCES = ["specialization.json"]

def build():
    source = load_interim_payload("kz_employment")
    cities = json.loads((WEB_DATA / "cities.json").read_text())
    states = json.loads((WEB_DATA / "states.json").read_text())
    write_web("specialization.json", {"version": 1, "country": "kz", "vintage": source.get("vintage"),
        "sources": ["kz_employment"], "available": False,
        "reason": "Нет принятой машиночитаемой выгрузки БНС по занятости в отраслях.",
        "rule": "Коэффициент локализации не рассчитывается без одного сопоставимого источника по регионам и стране.",
        "states": {s["fips"]: None for s in states}, "cities": {c["id"]: None for c in cities}})

def check(web_dir: Path):
    p = Path(web_dir) / "specialization.json"
    if not p.exists(): return [("NOTE", "specialization.json: не построен")]
    try: d = json.loads(p.read_text())
    except ValueError as exc: return [("FAIL", f"specialization.json: неверный JSON ({exc})")]
    if d.get("country") != "kz": return [("NOTE", "specialization.json: не казахстанский файл")]
    return [("PASS", "specialization.json: отсутствие отраслевых данных опубликовано явно")] if d.get("available") is False else [("FAIL", "specialization.json: неверное покрытие")]
