"""Kazakhstan's World Heritage List records from the UNESCO DataHub API."""

from __future__ import annotations

import json
import urllib.parse

from ..core.source import Source, SourceInfo

URL = "https://data.unesco.org/api/explore/v2.1/catalog/datasets/whc001/records?" + urllib.parse.urlencode({
    "where": "iso_codes = 'KZ'", "limit": "100",
})


class KazakhstanUnesco(Source):
    info = SourceInfo(
        id="kz_unesco", title="UNESCO DataHub: World Heritage List (whc001)",
        publisher="UNESCO", homepage="https://data.unesco.org/explore/dataset/whc001/",
        license="CC BY-SA 4.0, © UNESCO World Heritage Centre; производный слой чудес распространяется под той же лицензией CC BY-SA 4.0",
        description="Записи Всемирного наследия, отфильтрованные по ISO KZ, с координатами, годом включения, категорией и критериями. Набор whc001 обновляется ежегодно.",
        used_for=["Чудеса: объекты Всемирного наследия ЮНЕСКО в Казахстане"],
    )

    def fetch(self, force=False):
        self.download(URL, "whc001.json", force=force, headers={"User-Agent": "qaz-civ/0.1 (open-data-map)"})

    def process(self):
        rows = json.loads((self.raw_dir / "whc001.json").read_text()).get("results", [])
        records = []
        for row in rows:
            if "KZ" not in (row.get("iso_codes") or []):
                continue
            point = row.get("geo_point_2d") or {}
            if not isinstance(point.get("lon"), (int, float)) or not isinstance(point.get("lat"), (int, float)):
                continue
            records.append({
                "id": str(row.get("id_no") or row.get("uuid")), "name": row.get("name_ru") or row.get("name_en"),
                "name_en": row.get("name_en"), "lon": point["lon"], "lat": point["lat"],
                "iso_codes": row.get("iso_codes") or [],
                "year": int(row["date_inscribed"]) if str(row.get("date_inscribed", "")).isdigit() else None,
                "category": row.get("category"), "criteria": row.get("criteria_txt"), "area_hectares": row.get("area_hectares"),
            })
        return {"vintage": "UNESCO DataHub whc001", "_files": ["whc001.json"], "records": records}
