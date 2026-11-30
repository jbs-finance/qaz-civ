"""Dated population statements for Kazakhstan settlements from Wikidata.

The query deliberately makes one public request to the documented SPARQL
endpoint.  It requests the population statement, its point-in-time qualifier
and its references, rather than treating Wikidata's current display as a
source.  Builders select one newest dated statement per item.
"""

from __future__ import annotations

import json
import time
import urllib.parse

from ..core.source import Source, SourceInfo

ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "qaz-civ/0.1 (open-data-map; contact: https://jbs.finance/qaz-civ/)"
QUERY = """
SELECT ?place ?placeLabel ?coord ?population ?date ?kato ?parent ?instanceOf ?officialName ?statedIn ?referenceUrl WHERE {
  ?place wdt:P17 wd:Q232; wdt:P625 ?coord; p:P1082 ?statement.
  ?statement ps:P1082 ?population; pq:P585 ?date.
  OPTIONAL { ?place wdt:P1938 ?kato. }
  OPTIONAL { ?place wdt:P131 ?parent. }
  # Kept as raw fields: the builder accepts only settlements where P31 is
  # available, while still being able to use the existing pre-P31 cache.
  OPTIONAL { ?place wdt:P31 ?instanceOf. }
  OPTIONAL { ?place wdt:P1448 ?officialName. FILTER(LANG(?officialName) = "ru") }
  OPTIONAL {
    ?statement prov:wasDerivedFrom ?refnode.
    OPTIONAL { ?refnode pr:P248 ?statedIn. }
    OPTIONAL { ?refnode pr:P854 ?referenceUrl. }
  }
  FILTER(?population >= 10000)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "ru,en". }
}
ORDER BY ?place DESC(?date)
""".strip()

NAMES_QUERY = """
SELECT ?place (SAMPLE(?ruLabel) AS ?nameRu) (SAMPLE(?kkLabel) AS ?nameKk)
       (SAMPLE(?enLabel) AS ?nameEn) (SAMPLE(?nativeKk) AS ?nativeNameKk) WHERE {
  ?place wdt:P17 wd:Q232; p:P1082 ?statement.
  ?statement ps:P1082 ?population.
  FILTER(?population >= 10000)
  OPTIONAL { ?place rdfs:label ?ruLabel. FILTER(LANG(?ruLabel) = "ru") }
  OPTIONAL { ?place rdfs:label ?kkLabel. FILTER(LANG(?kkLabel) = "kk") }
  OPTIONAL { ?place rdfs:label ?enLabel. FILTER(LANG(?enLabel) = "en") }
  OPTIONAL { ?place wdt:P1705 ?nativeKk. FILTER(LANG(?nativeKk) = "kk") }
}
GROUP BY ?place
""".strip()


def _value(row: dict, key: str) -> str | None:
    value = row.get(key)
    return value.get("value") if isinstance(value, dict) else None


class KazakhstanWikidataCities(Source):
    info = SourceInfo(
        id="kz_wikidata_cities", title="Wikidata: датированные населения населённых пунктов Казахстана",
        publisher="Wikidata contributors", homepage="https://query.wikidata.org/",
        license="CC0 1.0",
        description="Публичный SPARQL-запрос населённых пунктов Казахстана с P1082, P585, P625, P1938 или P131, P31/P1448 и ссылками P248/P854. В карту попадают только записи с датой, координатой и населением не менее 10 000.",
        used_for=["Города Казахстана от 10 000 жителей", "Население городов", "Год оценки", "Ссылки на утверждения"],
    )

    def fetch(self, force=False):
        url = ENDPOINT + "?" + urllib.parse.urlencode({"query": QUERY, "format": "json"})
        self.download(url, "cities.sparql.json", force=force, headers={
            "User-Agent": USER_AGENT, "Accept": "application/sparql-results+json",
        })
        # One ordinary follow-up query supplies the three display languages.
        # Keep a pause between endpoint requests as requested by WDQS etiquette.
        time.sleep(1)
        names_url = ENDPOINT + "?" + urllib.parse.urlencode({"query": NAMES_QUERY, "format": "json"})
        self.download(names_url, "city_names.sparql.json", force=force, headers={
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
            # Keep the raw statements.  The builder removes country-level rows and
            # selects the newest usable observation per settlement.
            qid = (_value(row, "place") or "").rsplit("/", 1)[-1]
            out.append({
                "id": qid,
                "name": _value(row, "placeLabel"), "coord": _value(row, "coord"),
                "population": _value(row, "population"), "date": _value(row, "date"),
                "kato": _value(row, "kato"),
                "parent": (_value(row, "parent") or "").rsplit("/", 1)[-1] or None,
                "p31": (_value(row, "instanceOf") or "").rsplit("/", 1)[-1] or None,
                "official_name": _value(row, "officialName"),
                "stated_in": (_value(row, "statedIn") or "").rsplit("/", 1)[-1] or None,
                "reference_url": _value(row, "referenceUrl"),
                **names.get(qid, {}),
            })
        files = ["cities.sparql.json"] + (["city_names.sparql.json"] if names_path.exists() else [])
        return {"vintage": "Wikidata SPARQL: P1082 с квалификатором P585 и многоязычные названия",
                "_files": files, "rows": out}
