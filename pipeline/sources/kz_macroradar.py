"""Public MacroRadar catalog and selected regional series."""

from __future__ import annotations

import json

from ..core.kz_regions import kato
from ..core.source import Source, SourceInfo

BASE = "https://jbs.finance/macroradar/data/radars"
CATALOG = f"{BASE}/catalog.json"


class KazakhstanMacroRadar(Source):
    info = SourceInfo(
        id="kz_macroradar", title="MacroRadar: региональные показатели Казахстана",
        publisher="JB Solutions", homepage="https://jbs.finance/macroradar/",
        license="Собственные данные JBS Finance, повторное использование в проектах JBS разрешено владельцем; первоисточник (БНС, Минфин) и ссылка указаны у каждого ряда",
        description="Последние наблюдения и опубликованная история с 2020 года открытых региональных рядов MacroRadar. Исторические алиасы регионов нормализуются к двухзначному КАТО.",
        used_for=["Население регионов", "Занятость", "Безработица", "Зарплата", "Цены жилья", "Врачи", "Доходы бюджета", "Линзы"],
    )

    def fetch(self, force=False):
        path = self.download(CATALOG, "catalog.json", force=force)
        catalog = json.loads(path.read_text())["series"]
        # All regional rows are retained: a new useful lens does not require a
        # second network-discovery mechanism.  The files are small JSON payloads.
        for row in catalog:
            if row.get("public") and kato(row.get("geo_id")):
                sid = row["series_id"]
                self.download(f"{BASE}/series/{sid}.json", f"series/{sid}.json", force=force)

    def process(self):
        catalog = json.loads((self.raw_dir / "catalog.json").read_text())["series"]
        rows, files = [], ["catalog.json"]
        for meta in catalog:
            sid = meta.get("series_id")
            rel = f"series/{sid}.json"
            path = self.raw_dir / rel
            code = kato(meta.get("geo_id"))
            if not code or not path.exists():
                continue
            payload = json.loads(path.read_text())
            obs = [o for o in payload.get("obs", []) if isinstance(o.get("value"), (int, float))]
            if not obs:
                continue
            # Keep the complete published history.  Phase 6 deliberately uses
            # the source's periods rather than inventing an annual interpolation.
            history = [
                {"period": str(o.get("period")), "value": o["value"]}
                for o in sorted(obs, key=lambda o: str(o.get("period", "")))
                if str(o.get("period", "")) >= "2020"
            ]
            last = max(obs, key=lambda o: str(o.get("period", "")))
            rows.append({"kato": code, "series_id": sid, "name": meta.get("name_ru"), "unit": meta.get("unit"),
                         "value": last["value"], "as_of": last.get("period"), "source": meta.get("source", {}),
                         "geo_id_raw": meta.get("geo_id"), "history": history})
            files.append(rel)
        return {"vintage": "MacroRadar public catalog", "_files": files, "rows": rows}
