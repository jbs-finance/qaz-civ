"""Kazakhstan City View demographics, with explicit null coverage.

No accepted BNS table currently gives the required city-level Census 2021
breakdown.  Keeping one null row per real city lets the frontend render an
honest, translated empty state and gives later imports a stable contract.
"""
from __future__ import annotations
import json
from pathlib import Path
from ..core.paths import WEB_DATA
from ..core.store import load_interim_payload, write_web

REQUIRES = ["kz_census2021", "cities.json"]
PRODUCES = ["citizens.json"]

def build():
    cities = json.loads((WEB_DATA / "cities.json").read_text())
    payload = load_interim_payload("kz_census2021")
    census = payload.get("data", payload)
    census2021 = census["census2021"]
    write_web("citizens.json", {
        "version": 1, "country": "kz", "vintage": census.get("vintage"), "year": 2021,
        "sources": ["kz_census2021"], "available": False,
        "reason": census2021["reason"], "attempts": census2021["attempts"],
        "groups": {}, "national": None, "cities": {c["id"]: None for c in cities},
    })

def check(web_dir: Path):
    p = Path(web_dir) / "citizens.json"
    if not p.exists(): return [("NOTE", "citizens.json: не построен")]
    try: doc = json.loads(p.read_text())
    except ValueError as exc: return [("FAIL", f"citizens.json: неверный JSON ({exc})")]
    if doc.get("country") != "kz": return [("NOTE", "citizens.json: не казахстанский файл")]
    if doc.get("available") is not False or not isinstance(doc.get("reason"), str):
        return [("FAIL", "citizens.json: требуется явное состояние отсутствия данных")]
    cities = json.loads((Path(web_dir) / "cities.json").read_text())
    ids = {c.get("id") for c in cities}
    if set(doc.get("cities", {})) != ids or any(v is not None for v in doc["cities"].values()):
        return [("FAIL", "citizens.json: строки городов должны быть полными и null без выгрузки")]
    return [("PASS", f"citizens.json: {len(ids)} городов, переписные показатели явно недоступны")]
