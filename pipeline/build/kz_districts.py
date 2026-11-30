"""Kazakhstan districts contract: no BNS employment import means no districts."""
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
    write_web("districts.json", {"version": 1, "country": "kz", "vintage": employment.get("vintage"),
        "sources": ["kz_employment"], "available": False,
        "reason": "Нет принятой машиночитаемой выгрузки занятости по отраслям.",
        "rule": "Районы-специализации появятся после расчёта коэффициента локализации по сопоставимой занятости.",
        "catalog": [], "national": None, "cities": {c["id"]: None for c in cities}, "counties": {}})

def check(web_dir: Path):
    p = Path(web_dir) / "districts.json"
    if not p.exists(): return [("NOTE", "districts.json: не построен")]
    try: d = json.loads(p.read_text())
    except ValueError as exc: return [("FAIL", f"districts.json: неверный JSON ({exc})")]
    if d.get("country") != "kz": return [("NOTE", "districts.json: не казахстанский файл")]
    return [("PASS", "districts.json: отсутствие специализаций опубликовано явно")] if d.get("available") is False else [("FAIL", "districts.json: неверное покрытие")]
