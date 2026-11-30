"""Public OSM extraction and military land use from the Geofabrik PBF."""

from __future__ import annotations

import datetime as dt

from ..core.source import Source, SourceInfo
from .kz_osm_places import PBF_URL, PBF
from .kz_osm_power import extract_features


class KazakhstanOsmLanduse(Source):
    info = SourceInfo(
        id="kz_osm_landuse",
        title="OpenStreetMap Kazakhstan extraction and military land use",
        publisher="Geofabrik GmbH and OpenStreetMap contributors",
        homepage="https://download.geofabrik.de/asia/kazakhstan.html",
        license="Open Data Commons Open Database License 1.0 (ODbL), © участники OpenStreetMap; https://www.openstreetmap.org/copyright",
        description="Публичные объекты landuse=quarry, man_made=mineshaft, industrial=mine и landuse=military. Военный слой содержит только центроид и площадь открытого контура OSM, без назначения, персонала и оценки важности.",
        used_for=["Карьеры и шахты", "Публичные контуры территорий OSM landuse=military"],
    )

    def fetch(self, force=False):
        if not force:
            for source_id in ("kz_osm_power", "kz_osm_places"):
                try:
                    self.reuse_cached(PBF, source_id)
                    return
                except FileNotFoundError:
                    pass
        self.download(PBF_URL, PBF, force=force, expect_binary=True)

    def process(self):
        path = self.raw_dir / PBF
        retrieved = dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).date().isoformat()
        return {"vintage": f"Выгрузка OSM Geofabrik, загружена {retrieved}", "_files": [PBF],
                "features": extract_features(path, "landuse")}
