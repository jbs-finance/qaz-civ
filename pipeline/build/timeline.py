"""Published, regional MacroRadar time series for the map time slider."""
from __future__ import annotations

import json
from pathlib import Path

from ..core.store import load_interim, write_web

REQUIRES = ["kz_macroradar", "_kz_world"]
PRODUCES = ["timeline.json"]

METRICS = (
    ("salary", "Зарплата", ("заработ",), "тенге"),
    ("housing", "Цены жилья", ("жиль",), "тенге"),
    ("unemployment", "Безработица", ("безработ",), "% рабочей силы"),
)


def _pick(rows, words):
    return [r for r in rows if all(word in str(r.get("name") or "").lower() for word in words)
            and len(r.get("history") or []) >= 2]


def build():
    rows = load_interim("kz_macroradar")["rows"]
    metrics = []
    for mid, name, words, unit in METRICS:
        candidates = _pick(rows, words)
        by_region = {r["kato"]: r for r in candidates}
        # A slider must compare like with like.  Do not show a partial series
        # as a regional comparison, even when one region happens to have it.
        if len(by_region) != 20:
            metrics.append({"id": mid, "name": name, "unit": unit, "regions": {}, "series_ids": [],
                            "reason": "Нет опубликованного ряда MacroRadar с 2020 года для всех 20 регионов."})
            continue
        metrics.append({"id": mid, "name": name, "unit": unit, "reason": None,
                        "series_ids": sorted(r["series_id"] for r in by_region.values()),
                        "regions": {code: {"series_id": r["series_id"], "as_of": r["as_of"],
                                           "values": r["history"]} for code, r in sorted(by_region.items())}})
    write_web("timeline.json", {"version": 1, "vintage": "MacroRadar: опубликованные наблюдения с 2020 года",
                                 "sources": ["kz_macroradar"], "metrics": metrics})


def check(web_dir: Path):
    path = Path(web_dir) / "timeline.json"
    if not path.exists(): return [("NOTE", "timeline.json не построен")]
    try: doc = json.loads(path.read_text())
    except Exception as exc: return [("FAIL", f"timeline.json: {exc}")]
    metrics = doc.get("metrics")
    if not isinstance(metrics, list) or {m.get("id") for m in metrics} != {m[0] for m in METRICS}:
        return [("FAIL", "timeline.json: нужны salary, housing и unemployment")]
    bad = [m.get("id") for m in metrics if not isinstance(m.get("regions"), dict) or not isinstance(m.get("reason"), (str, type(None)))]
    return [("FAIL", f"timeline.json: неверные метрики {bad}")] if bad else [("PASS", f"timeline.json: {len(metrics)} метрики")]
