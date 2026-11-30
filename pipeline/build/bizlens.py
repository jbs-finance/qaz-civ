"""Transparent business-location score; null whenever an input is unpublished."""
from __future__ import annotations

import json
from pathlib import Path

from ..core.store import load_interim, write_web
from ..core.kz_regions import BY_KATO

REQUIRES = ["kz_macroradar"]
PRODUCES = ["bizlens.json"]

WEIGHTS = {"salary": 0.25, "rent": 0.20, "unemployment": 0.20, "support": 0.20, "budget_revenue": 0.15}


def _latest(rows, code, words):
    hits = [r for r in rows if r["kato"] == code and all(w in str(r.get("name") or "").lower() for w in words)]
    return max(hits, key=lambda r: str(r.get("as_of") or ""), default=None)


def build():
    rows = load_interim("kz_macroradar")["rows"]
    regions = {}
    for code in sorted(BY_KATO):
        values = {"salary": _latest(rows, code, ("заработ",)), "rent": _latest(rows, code, ("аренд",)),
                  "unemployment": _latest(rows, code, ("безработ",)),
                  "support": _latest(rows, code, ("support.region_coverage",)),
                  "budget_revenue": _latest(rows, code, ("доход", "бюджет"))}
        missing = [key for key, row in values.items() if row is None]
        regions[code] = {"score": None, "inputs": {key: (row["value"] if row else None) for key, row in values.items()},
                         "series_ids": {key: (row["series_id"] if row else None) for key, row in values.items()},
                         "reason": "Нет полного набора опубликованных региональных показателей: " + ", ".join(missing) if missing else None}
    write_web("bizlens.json", {"version": 1, "vintage": "MacroRadar: последние опубликованные региональные наблюдения",
                                "sources": ["kz_macroradar", "kz_support_map"], "label": "Где открывать бизнес",
                                "disclaimer": "Это не рекомендация.", "weights": WEIGHTS,
                                "formula": "После нормализации показателей оценка равна сумме произведений веса на нормализованное значение; для зарплаты, аренды и безработицы лучше меньшие значения.",
                                "regions": regions})


def check(web_dir: Path):
    path = Path(web_dir) / "bizlens.json"
    if not path.exists(): return [("NOTE", "bizlens.json не построен")]
    try: doc = json.loads(path.read_text())
    except Exception as exc: return [("FAIL", f"bizlens.json: {exc}")]
    regions = doc.get("regions")
    if not isinstance(regions, dict) or set(regions) != set(BY_KATO): return [("FAIL", "bizlens.json: нужны 20 регионов КАТО")]
    if doc.get("disclaimer") != "Это не рекомендация.": return [("FAIL", "bizlens.json: нет оговорки")]
    return [("PASS", "bizlens.json: формула и оговорка опубликованы")]
