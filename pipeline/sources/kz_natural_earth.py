"""Natural Earth physical geography around Kazakhstan."""

from ..core.geo import bbox_intersects, geojson_lines, geojson_rings, load_geojson
from ..core.source import Source, SourceInfo

TAG = "v5.1.2"
BASE = f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{TAG}/geojson"
BBOX = (44.0, 38.0, 90.0, 58.0)
FILES = [
    "ne_50m_admin_0_countries",
    "ne_10m_lakes",
    "ne_50m_rivers_lake_centerlines",
    "ne_10m_rivers_lake_centerlines",
    "ne_10m_roads",
    "ne_10m_railroads",
    "ne_10m_airports",
]

# At overview scale, smaller lakes become isolated blue dots. Keep the named water bodies required by the
# Kazakhstan map and rasterise their actual 1:10m polygons in the builder. The two Aral polygons are separate
# features in Natural Earth, so the current Small and Large Aral outlines remain distinct.
MAP_LAKES = {
    "Lake Balkhash", "South Aral Sea", "North Aral Sea", "Lake Zaysan", "Alakol", "Kapchagay Reservoir",
}


class KazakhstanNaturalEarth(Source):
    info = SourceInfo(
        id="kz_natural_earth", title="Natural Earth 1:10m and 1:50m v5.1.2", publisher="Natural Earth",
        homepage="https://www.naturalearthdata.com/", license="Public domain",
        description="Соседние страны 1:50m, выбранные крупные озёра, реки, дороги, железные дороги и аэропорты "
        "1:10m. Версия закреплена на v5.1.2. Транспорт показан как картографическая графика: набор не "
        "публикует пассажиропоток, грузооборот или полноту сети.",
        used_for=["Соседние страны", "Каспий и озёра", "Крупные реки", "Дороги и железные дороги",
                  "Байконур как чудо"],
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
        roads = []
        for f in features("ne_10m_roads"):
            p = f["properties"]
            if p.get("featurecla") == "Ferry" or p.get("type") == "Ferry Route":
                continue
            lines = [line for line in geojson_lines(f["geometry"]) if bbox_intersects(line, BBOX)]
            if lines:
                roads.append({
                    "type": p.get("type"), "name": p.get("name") or None,
                    "scalerank": p.get("scalerank"), "expressway": int(p.get("expressway") or 0),
                    "lines": lines,
                })
        rail = []
        for f in features("ne_10m_railroads"):
            p = f["properties"]
            lines = [line for line in geojson_lines(f["geometry"]) if bbox_intersects(line, BBOX)]
            if lines:
                rail.append({"scalerank": p.get("scalerank"), "category": p.get("category"), "lines": lines})

        def points(name):
            out = []
            for f in features(name):
                if f["geometry"].get("type") != "Point":
                    continue
                lon, lat = f["geometry"]["coordinates"][:2]
                if not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]):
                    continue
                p = f["properties"]
                out.append({
                    "id": str(p.get("iata_code") or p.get("gps_code") or p.get("ne_id")),
                    "name": p.get("name_ru") or p.get("name") or p.get("name_en"),
                    "name_en": p.get("name_en") or p.get("name"),
                    "type": p.get("type"), "iata": p.get("iata_code") or None,
                    "gps": p.get("gps_code") or None, "scalerank": p.get("scalerank"),
                    "wikidata": p.get("wikidataid") or None, "lon": lon, "lat": lat,
                })
            return out

        airports = points("ne_10m_airports")
        return {"vintage": f"Natural Earth {TAG}", "_files": [f"{TAG}/{n}.geojson" for n in FILES],
                "countries": countries, "lakes": lakes, "rivers": rivers, "roads": roads, "rail": rail,
                "airports": airports}
