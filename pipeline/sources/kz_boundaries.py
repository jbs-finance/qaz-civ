"""Current Kazakhstan administrative boundaries, distributed as GeoJSON."""

from __future__ import annotations

from ..core.geo import geojson_rings, load_geojson
from ..core.source import Source, SourceInfo

SERVICE = (
    "https://services8.arcgis.com/GyR85gR88mMqIY4t/arcgis/rest/services/"
    "Open_dataset_of_administrative_boundaries_of_Kazakhstan_WFL1/FeatureServer"
)
QUERY = "query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=geojson"

# The first two digits are both the KATO top-level prefix and the numeric part of ISO 3166-2:KZ.
# Names are the Russian publisher labels after whitespace/case normalisation.
KATO = {
    "ОБЛАСТЬ АБАЙ": "10", "АКМОЛИНСКАЯ ОБЛАСТЬ": "11", "АКТЮБИНСКАЯ ОБЛАСТЬ": "15",
    "АЛМАТИНСКАЯ ОБЛАСТЬ": "19", "АТЫРАУСКАЯ ОБЛАСТЬ": "23", "ЗАПАДНО-КАЗАХСТАНСКАЯ ОБЛАСТЬ": "27",
    "ЖАМБЫЛСКАЯ ОБЛАСТЬ": "31", "ОБЛАСТЬ ЖЕТІСУ": "33", "КАРАГАНДИНСКАЯ ОБЛАСТЬ": "35",
    "КОСТАНАЙСКАЯ ОБЛАСТЬ": "39", "КЫЗЫЛОРДИНСКАЯ ОБЛАСТЬ": "43", "МАНГИСТАУСКАЯ ОБЛАСТЬ": "47",
    "ПАВЛОДАРСКАЯ ОБЛАСТЬ": "55", "СЕВЕРО-КАЗАХСТАНСКАЯ ОБЛАСТЬ": "59", "ТУРКЕСТАНСКАЯ ОБЛАСТЬ": "61",
    "ОБЛАСТЬ ҰЛЫТАУ": "62", "ВОСТОЧНО-КАЗАХСТАНСКАЯ ОБЛАСТЬ": "63",
    "Г.АСТАНА": "71", "Г.АЛМАТЫ": "75", "Г.ШЫМКЕНТ": "79",
}
DISPLAY_RU = {"10": "Абайская область", "33": "Область Жетісу", "62": "Область Ұлытау"}


def clean(value: str | None) -> str:
    return " ".join((value or "").split())


def russian_name(value: str | None) -> str:
    name = clean(value).title().replace(" Область", " область")
    return name[2:] if name.startswith("Г.") else name


class KazakhstanBoundaries(Source):
    info = SourceInfo(
        id="kz_boundaries",
        title="Административные границы Казахстана",
        publisher="OpenStreetMap contributors, dataset by Tolegen Akynzhanov",
        homepage="https://www.arcgis.com/home/item.html?id=e7c6ab14781c4729a1cb20ffef9cde0d",
        license="Open Data Commons Open Database License 1.0 (ODbL), © участники OpenStreetMap; производные данные карты (границы, пункты) распространяются под ODbL: https://www.openstreetmap.org/copyright",
        description="Границы из OpenStreetMap, опубликованные как GeoJSON с названиями на казахском, английском и русском. Набор содержит реформированные в 2022 году регионы.",
        used_for=["Границы 20 регионов", "Границы районов и городов областного значения", "Владение гексами"],
    )

    FILES = {"adm1.geojson": 1, "adm2.geojson": 0}

    def fetch(self, force=False):
        for name, layer in self.FILES.items():
            self.download(f"{SERVICE}/{layer}/{QUERY}", name, force=force)

    def process(self):
        regions = []
        for f in load_geojson(self.raw_dir / "adm1.geojson"):
            p = f["properties"]
            ru = clean(p.get("taldau")).upper()
            if ru not in KATO:
                raise ValueError(f"unknown region label in boundary source: {ru!r}")
            regions.append({
                "fips": KATO[ru], "abbr": f"KZ-{KATO[ru]}",
                "name": DISPLAY_RU.get(KATO[ru], russian_name(p.get("taldau"))),
                "name_kk": clean(p.get("name_kk")), "name_en": clean(p.get("name_en")),
                "osm_id": str(p.get("osm_id")), "rings": geojson_rings(f["geometry"]),
            })
        if len(regions) != 20 or set(KATO.values()) != {r["fips"] for r in regions}:
            raise ValueError(f"expected all 20 Kazakhstan regions, got {len(regions)}")
        regions.sort(key=lambda r: r["fips"])
        districts = []
        for f in load_geojson(self.raw_dir / "adm2.geojson"):
            p = f["properties"]
            osm_id = str(p.get("osm_id") or "").strip()
            geoid = f"osm-{osm_id}" if osm_id.isdigit() else f"arcgis-{int(p['OBJECTID'])}"
            districts.append({
                "geoid": geoid, "name": russian_name(p.get("taldau")),
                "name_kk": clean(p.get("name_kk")), "name_en": clean(p.get("name_en")),
                "region_kk": clean(p.get("oblast_kk")), "region_en": clean(p.get("oblast_en")),
                "rings": geojson_rings(f["geometry"]),
            })
        if len(districts) < 200:
            raise ValueError(f"expected about 220 second-level units, got {len(districts)}")
        districts.sort(key=lambda r: r["geoid"])
        return {
            "vintage": "OpenStreetMap based export, ArcGIS item modified 2025-06-20",
            "_files": list(self.FILES), "states": regions, "counties": districts,
        }
