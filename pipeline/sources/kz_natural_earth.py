"""Natural Earth physical geography around Kazakhstan."""

from ..core.geo import bbox_intersects, geojson_lines, geojson_rings, load_geojson
from ..core.source import Source, SourceInfo

TAG = "v5.1.2"
BASE = f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{TAG}/geojson"
BBOX = (44.0, 38.0, 90.0, 58.0)
FILES = ["ne_50m_admin_0_countries", "ne_10m_lakes", "ne_50m_rivers_lake_centerlines", "ne_10m_rivers_lake_centerlines"]

# At 25 km per hex, smaller lakes become isolated blue dots. Keep the named water bodies required by the
# Kazakhstan map and rasterise their actual 1:10m polygons in the builder. The two Aral polygons are separate
# features in Natural Earth, so the current Small and Large Aral outlines remain distinct.
MAP_LAKES = {
    "Lake Balkhash", "South Aral Sea", "North Aral Sea", "Lake Zaysan", "Alakol", "Kapchagay Reservoir",
}


class KazakhstanNaturalEarth(Source):
    info = SourceInfo(
        id="kz_natural_earth", title="Natural Earth 1:10m and 1:50m v5.1.2", publisher="Natural Earth",
        homepage="https://www.naturalearthdata.com/", license="Public domain",
        description="Соседние страны 1:50m, выбранные крупные озёра и реки 1:10m. Версия закреплена на v5.1.2.",
        used_for=["Соседние страны", "Каспий и озёра", "Крупные реки"],
    )

    def fetch(self, force=False):
        for name in FILES:
            self.download(f"{BASE}/{name}.geojson", f"{TAG}/{name}.geojson", force=force)

    def process(self):
        def features(name):
            return load_geojson(self.raw_dir / f"{TAG}/{name}.geojson")
        countries = []
        for f in features(FILES[0]):
            if f["properties"].get("ADM0_A3") == "KAZ":
                continue
            rings = [r for r in geojson_rings(f["geometry"]) if bbox_intersects(r, BBOX)]
            if rings:
                countries.append({"name": f["properties"].get("ADMIN"), "rings": rings})
        lakes = []
        for f in features(FILES[1]):
            if f["properties"].get("name") not in MAP_LAKES:
                continue
            rings = geojson_rings(f["geometry"])
            if rings and any(bbox_intersects(r, BBOX) for r in rings):
                lakes.append({"name": f["properties"].get("name"),
                              "name_ru": f["properties"].get("name_ru"), "rings": rings})
        rivers = []
        # The 10m layer contains the Ili and Ishim omitted by the 50m generalisation.
        for f in features(FILES[3]):
            p = f["properties"]
            for line in geojson_lines(f["geometry"]):
                if bbox_intersects(line, BBOX):
                    rivers.append({"name": p.get("name"), "rank": int(p.get("scalerank") or 10), "line": line})
        return {"vintage": f"Natural Earth {TAG}", "_files": [f"{TAG}/{n}.geojson" for n in FILES],
                "countries": countries, "lakes": lakes, "rivers": rivers}
