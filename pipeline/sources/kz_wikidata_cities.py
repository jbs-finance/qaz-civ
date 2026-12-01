"""Coordinates and multilingual names of Kazakhstan settlements from Wikidata."""

from __future__ import annotations

import json
import urllib.parse

from ..core.source import Source, SourceInfo

ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "qaz-civ/0.1 (open-data-map; contact: https://jbs.finance/qaz-civ/)"
QUERY = """
SELECT DISTINCT ?place ?coord ?kato ?parent ?instanceOf ?officialName
       ?nameRu ?nameKk ?nameEn ?nativeNameKk WHERE {
  VALUES ?instanceOf { wd:Q515 wd:Q2456318 wd:Q3957 wd:Q486972 wd:Q5084 wd:Q532 }
  ?place wdt:P17 wd:Q232; wdt:P625 ?coord; wdt:P31 ?instanceOf.
  OPTIONAL { ?place wdt:P1938 ?kato. }
  OPTIONAL { ?place wdt:P131 ?parent. }
  OPTIONAL { ?place wdt:P1448 ?officialName. FILTER(LANG(?officialName) = "ru") }
  OPTIONAL { ?place rdfs:label ?nameRu. FILTER(LANG(?nameRu) = "ru") }
  OPTIONAL { ?place rdfs:label ?nameKk. FILTER(LANG(?nameKk) = "kk") }
  OPTIONAL { ?place rdfs:label ?nameEn. FILTER(LANG(?nameEn) = "en") }
  OPTIONAL { ?place wdt:P1705 ?nativeNameKk. FILTER(LANG(?nativeNameKk) = "kk") }
}
ORDER BY ?place
""".strip()


def _value(row: dict, key: str) -> str | None:
    value = row.get(key)
    return value.get("value") if isinstance(value, dict) else None


class KazakhstanWikidataCities(Source):
    info = SourceInfo(
        id="kz_wikidata_cities", title="Wikidata: координаты и названия населённых пунктов Казахстана",
        publisher="Wikidata contributors", homepage="https://query.wikidata.org/",
        license="CC0 1.0",
        description="Публичный SPARQL-запрос координат P625, КАТО P1938, административной связи P131 и многоязычных названий. Численность P1082 не запрашивается и не используется.",
        used_for=["Координаты городов и поселков", "Русские, казахские и английские названия"],
    )

    def fetch(self, force=False):
        url = ENDPOINT + "?" + urllib.parse.urlencode({"query": QUERY, "format": "json"})
        self.download(url, "cities.sparql.json", force=force, headers={
            "User-Agent": USER_AGENT, "Accept": "application/sparql-results+json",
        })

    def process(self):
        rows = json.loads((self.raw_dir / "cities.sparql.json").read_text())["results"]["bindings"]
        names_path = self.raw_dir / "city_names.sparql.json"
        names = {}
        if names_path.exists():
            for row in json.loads(names_path.read_text())["results"]["bindings"]:
                qid = (_value(row, "place") or "").rsplit("/", 1)[-1]
                names[qid] = {
                    "name_ru": _value(row, "nameRu"),
                    "name_kk": _value(row, "nameKk") or _value(row, "nativeNameKk"),
                    "name_en": _value(row, "nameEn"),
                }
        out = []
        for row in rows:
            qid = (_value(row, "place") or "").rsplit("/", 1)[-1]
            inline_names = {
                "name_ru": _value(row, "nameRu"),
                "name_kk": _value(row, "nameKk") or _value(row, "nativeNameKk"),
                "name_en": _value(row, "nameEn"),
            }
            display_name = inline_names["name_ru"] or inline_names["name_kk"] or inline_names["name_en"]
            out.append({
                "id": qid, "name": _value(row, "placeLabel") or display_name,
                "coord": _value(row, "coord"),
                "kato": _value(row, "kato"),
                "parent": (_value(row, "parent") or "").rsplit("/", 1)[-1] or None,
                "p31": (_value(row, "instanceOf") or "").rsplit("/", 1)[-1] or None,
                "official_name": _value(row, "officialName"),
                **{key: value or names.get(qid, {}).get(key) for key, value in inline_names.items()},
            })
        files = ["cities.sparql.json"] + (["city_names.sparql.json"] if names_path.exists() else [])
        return {"vintage": "Wikidata SPARQL: координаты, типы и многоязычные названия, без P1082",
                "_files": files, "rows": out}
