"""Explicit unavailable Kazakhstan natural hazard variant."""

from __future__ import annotations

import json
from pathlib import Path

from ..core.store import load_interim, write_web

REQUIRES = ["_kz_scaffold", "kz_emergency"]
PRODUCES = ["disasters.json"]


def build():
    source = load_interim("kz_emergency")
    write_web("disasters.json", {"version": 1, "country": "kz", "sources": ["kz_emergency"],
        "vintage": source.get("vintage"), "available": False, "reason": source.get("reason"),
        "regions": {}, "types": [], "rule": None})


def check(web_dir: Path):
    path = Path(web_dir) / "disasters.json"
    if not path.exists(): return [("NOTE", "disasters.json не построен")]
    doc = json.loads(path.read_text())
    if doc.get("available") is not False or not doc.get("reason") or doc.get("regions") != {}:
        return [("FAIL", "disasters.json должен быть явным пустым вариантом с причиной")]
    return [("NOTE", f"disasters.json: {doc['reason']}")]
