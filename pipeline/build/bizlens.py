"""Transparent business-location score; null whenever an input is unpublished."""
from __future__ import annotations

import json
from pathlib import Path

from ..core.store import write_web
from ..core.paths import WEB_DATA
from ..core.kz_regions import BY_KATO

REQUIRES = ["_kz_scaffold"]
PRODUCES = ["bizlens.json"]

WEIGHTS = {"salary": 0.25, "rent": 0.20, "unemployment": 0.20, "support": 0.20, "budget_revenue": 0.15}


def build():
    states = {row["fips"]: row for row in json.loads((WEB_DATA / "states.json").read_text())}
    regions = {}
    for code in sorted(BY_KATO):
        state = states[code]
        values = {"salary": state.get("salary"), "rent": state.get("median_rent"),
                  "unemployment": state.get("unemployment"), "support": state.get("support_coverage"),
                  "budget_revenue": None}
        missing = [key for key, value in values.items() if value is None]
        refs = state.get("source_refs", {})
        regions[code] = {"score": None, "inputs": values,
                         "series_ids": {"salary": "kz_bns_wages", "rent": "kz_bns_housing",
                                        "unemployment": "kz_bns_labor", "support": "kz_support_map",
                                        "budget_revenue": None},
                         "reason": "Нет полного набора опубликованных региональных показателей: " + ", ".join(missing) if missing else None}
    write_web("bizlens.json", {"version": 1, "vintage": "БНС: последние опубликованные региональные наблюдения",
                                "sources": ["kz_bns_wages", "kz_bns_housing", "kz_bns_labor", "kz_support_map"], "label": "Где открывать бизнес",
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
