"""Kazakhstan City View demographics with honest regional context."""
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
    age = census["age_groups"]
    groups = {"age": [
        {"key": "child", "label": "от 0 до 14 лет", "ranges": age["groups"]["child"]},
        {"key": "young", "label": "от 15 до 29 лет", "ranges": age["groups"]["young"]},
        {"key": "midlife", "label": "от 30 до 64 лет", "ranges": age["groups"]["midlife"]},
        {"key": "elder", "label": "65 лет и старше", "ranges": age["groups"]["elder"]},
    ]}
    write_web("citizens.json", {
        "version": 1, "country": "kz", "vintage": f"БНС: возрастные группы на начало {age['year']} года",
        "year": age["year"], "sources": ["kz_census2021"], "available": True, "scope": "regional",
        "reason": census2021["reason"], "attempts": census2021["attempts"],
        "note": age["note"] + " Городские значения не рассчитываются из региональных.",
        "groups": groups, "national": {"age": age["national"], "specialists": []},
        "states": {code: {"age": row, "context": "regional"} for code, row in age["regions"].items()},
        "cities": {c["id"]: None for c in cities},
    })

def check(web_dir: Path):
    p = Path(web_dir) / "citizens.json"
    if not p.exists(): return [("NOTE", "citizens.json: не построен")]
    try: doc = json.loads(p.read_text())
    except ValueError as exc: return [("FAIL", f"citizens.json: неверный JSON ({exc})")]
    if doc.get("country") != "kz": return [("NOTE", "citizens.json: не казахстанский файл")]
    if doc.get("available") is not True or doc.get("scope") != "regional":
        return [("FAIL", "citizens.json: требуется региональное покрытие возраста")]
    cities = json.loads((Path(web_dir) / "cities.json").read_text())
    ids = {c.get("id") for c in cities}
    if set(doc.get("cities", {})) != ids or any(v is not None for v in doc["cities"].values()):
        return [("FAIL", "citizens.json: строки городов должны быть полными и null без городской выгрузки")]
    states = doc.get("states", {})
    if len(states) != 20 or any(set(row.get("age", {}).get("counts", {})) != {"child", "young", "midlife", "elder"} for row in states.values()):
        return [("FAIL", "citizens.json: возраст должен покрывать 20 регионов и четыре группы")]
    return [("PASS", f"citizens.json: возраст для 20 регионов; {len(ids)} городских строк оставлены null")]
