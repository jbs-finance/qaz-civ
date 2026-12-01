"""Published regional BNS series for the map time slider."""
from __future__ import annotations

import json
from pathlib import Path

from ..core.store import load_interim, write_web

REQUIRES = ["kz_bns_taldau", "kz_bns_wages", "kz_bns_housing", "_kz_world"]
PRODUCES = ["timeline.json"]

METRICS = (
    ("salary", "Зарплата", ("заработ",), "тенге"),
    ("housing", "Цены жилья", ("жиль",), "тенге"),
    ("unemployment", "Безработица", ("безработ",), "% рабочей силы"),
)


def build():
    indicators = load_interim("kz_bns_taldau")["indicators"]
    metrics = []
    for mid, name, _words, unit in METRICS:
        source = indicators.get(mid)
        if source is None:
            metrics.append({"id": mid, "name": name, "unit": unit, "regions": {}, "series_ids": [],
                            "reason": "БНС публикует используемый выпуск как один период без сопоставимой истории в этом источнике."})
            continue
        metrics.append({"id": mid, "name": name, "unit": unit, "reason": None,
                        "series_ids": [source["code"]],
                        "regions": {code: {"series_id": source["code"], "as_of": source["as_of"],
                                           "values": [{"period": row["period"], "value": row["value"]}
                                                      for row in source["history"][code]]}
                                    for code in sorted(source["regions"])}})
    write_web("timeline.json", {"version": 1, "vintage": "БНС и Талдау: опубликованные наблюдения с 2020 года",
                                 "sources": ["kz_bns_taldau", "kz_bns_wages", "kz_bns_housing"], "metrics": metrics})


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
