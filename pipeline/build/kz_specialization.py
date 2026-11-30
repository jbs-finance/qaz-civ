"""Regional employment specialisation from the BNS activity workbook."""
from __future__ import annotations
from pathlib import Path
import json
from ..core.store import load_interim_payload, write_web
from ..core.paths import WEB_DATA

REQUIRES = ["kz_employment", "cities.json", "states.json"]
PRODUCES = ["specialization.json"]

def build():
    payload = load_interim_payload("kz_employment")
    source = payload.get("data", payload)
    cities = json.loads((WEB_DATA / "cities.json").read_text())
    states = json.loads((WEB_DATA / "states.json").read_text())
    employment = source["employment"]
    national = employment["national"]
    keys = ("food", "production", "science", "culture")
    labels = {"food": "Еда (A)", "production": "Производство (B..F)",
              "science": "Наука (M,P)", "culture": "Культура (R)"}
    rows = {}
    for state in states:
        values = employment["regions"][state["fips"]]
        groups = {}
        for key in keys:
            share = values[key] / values["total"] if values.get(key) is not None and values.get("total") else None
            national_share = national[key] / national["total"] if national.get(key) is not None and national.get("total") else None
            groups[key] = {"employed": values.get(key), "share": round(share, 6) if share is not None else None,
                           "lq": round(share / national_share, 3) if share is not None and national_share else None}
        top = sorted(({"key": key, **value} for key, value in groups.items() if value["lq"] is not None),
                     key=lambda row: (-row["lq"], row["key"]))
        rows[state["fips"]] = {"employed": values["total"], "groups": groups,
                                "specialization": top[0]["key"] if top and top[0]["lq"] >= 1.0 else None,
                                "top": top}
    write_web("specialization.json", {"version": 1, "country": "kz", "vintage": payload.get("vintage"),
        "period": employment["period"], "sources": ["kz_employment"], "available": True,
        "catalog": [{"id": key, "name": labels[key]} for key in keys],
        "rule": "LQ = доля занятых группы ОКЭД в регионе, делённая на долю той же группы по Казахстану. Специализация региона: группа с наибольшим LQ, если LQ не меньше 1.",
        "national": {"employed": national["total"], "groups": {key: national[key] for key in keys}},
        "states": rows, "cities": {c["id"]: None for c in cities}})

def check(web_dir: Path):
    p = Path(web_dir) / "specialization.json"
    if not p.exists(): return [("NOTE", "specialization.json: не построен")]
    try: d = json.loads(p.read_text())
    except ValueError as exc: return [("FAIL", f"specialization.json: неверный JSON ({exc})")]
    if d.get("country") != "kz": return [("NOTE", "specialization.json: не казахстанский файл")]
    states = d.get("states")
    if d.get("available") is not True or not isinstance(states, dict) or len(states) != 20:
        return [("FAIL", "specialization.json: неверное покрытие")]
    if any(not isinstance(row, dict) or set(row.get("groups", {})) != {"food", "production", "science", "culture"} for row in states.values()):
        return [("FAIL", "specialization.json: неполные группы ОКЭД")]
    return [("PASS", "specialization.json: LQ рассчитан для 20 регионов по четырём группам ОКЭД")]
