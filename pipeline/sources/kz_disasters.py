"""GDACS events affecting Kazakhstan, from the public keyless GeoJSON API.

The source deliberately keeps publisher coordinates unchanged.  Assigning a
point to an official Kazakhstan region is a builder concern because it needs
the same boundary release as the map.
"""

from __future__ import annotations

import json

from ..core.source import Source, SourceInfo


API = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH"
HOMEPAGE = "https://www.gdacs.org/"
TERMS = "https://www.gdacs.org/Documents/2025/GDACS_Terms_of_use_Mar_25.pdf"
SINCE = "2000-01-01"
AS_OF = "2026-12-01"
PAGE_SIZE = 100
EVENT_CODES = ("EQ", "FL", "TC", "VO", "WF", "DR")
ALERT_LEVELS = ("green", "orange", "red")


def page_url(page: int, as_of: str = AS_OF) -> str:
    """Stable, human-readable API URL for one cached page."""
    return (
        f"{API}?eventlist={';'.join(EVENT_CODES)}&fromdate={SINCE}&todate={as_of}"
        f"&alertlevel={';'.join(ALERT_LEVELS)}&country=KAZ"
        f"&pagesize={PAGE_SIZE}&pagenumber={page}"
    )


def parse_pages(pages: list[dict], *, as_of: str = AS_OF) -> dict:
    """Validate and deduplicate the GDACS event-list pages."""
    events: dict[tuple[str, int], dict] = {}
    files = []
    for page_number, document in enumerate(pages, 1):
        features = document.get("features") if isinstance(document, dict) else None
        if document.get("type") != "FeatureCollection" or not isinstance(features, list):
            raise ValueError(f"GDACS page {page_number}: expected a GeoJSON FeatureCollection")
        files.append(f"events-{as_of}-page-{page_number:03d}.json")
        for feature in features:
            props = feature.get("properties") if isinstance(feature, dict) else None
            geometry = feature.get("geometry") if isinstance(feature, dict) else None
            coords = geometry.get("coordinates") if isinstance(geometry, dict) else None
            if not isinstance(props, dict) or geometry.get("type") != "Point":
                raise ValueError(f"GDACS page {page_number}: event is not a point feature")
            if not isinstance(coords, list) or len(coords) < 2 or not all(isinstance(v, (int, float)) for v in coords[:2]):
                raise ValueError(f"GDACS page {page_number}: event has no numeric centroid")
            code, event_id = props.get("eventtype"), props.get("eventid")
            if code not in EVENT_CODES or not isinstance(event_id, int):
                raise ValueError(f"GDACS page {page_number}: invalid event key {code!r}/{event_id!r}")
            started = props.get("fromdate")
            if not isinstance(started, str) or len(started) < 10:
                raise ValueError(f"GDACS {code}-{event_id}: missing start date")
            report = (props.get("url") or {}).get("report")
            if not isinstance(report, str) or not report.startswith("https://www.gdacs.org/"):
                raise ValueError(f"GDACS {code}-{event_id}: missing report URL")
            severity = props.get("severitydata") if isinstance(props.get("severitydata"), dict) else {}
            row = {
                "id": f"{code}-{event_id}",
                "event_code": code,
                "event_id": event_id,
                "date": started[:10],
                "end_date": (props.get("todate") or started)[:10],
                "title": props.get("name") or props.get("description") or None,
                "longitude": float(coords[0]),
                "latitude": float(coords[1]),
                "alert_level": str(props.get("alertlevel") or "").lower() or None,
                "severity": severity.get("severity"),
                "severity_unit": severity.get("severityunit") or None,
                "severity_text": severity.get("severitytext") or None,
                "affected_countries": [c.get("iso3") for c in props.get("affectedcountries", [])
                                       if isinstance(c, dict) and isinstance(c.get("iso3"), str)],
                "source_url": report,
            }
            events[(code, event_id)] = row
    if not events:
        raise ValueError("GDACS returned no Kazakhstan events")
    return {
        "vintage": f"GDACS events affecting Kazakhstan, {SINCE} to {as_of}",
        "_files": files,
        "country": "kz",
        "scope": "event centroid",
        "since": SINCE,
        "as_of": as_of,
        "terms_url": TERMS,
        "events": sorted(events.values(), key=lambda row: (row["date"], row["id"]), reverse=True),
    }


class KazakhstanDisasters(Source):
    info = SourceInfo(
        id="kz_disasters",
        title="GDACS multi-hazard events affecting Kazakhstan",
        publisher="Global Disaster Alert and Coordination System (GDACS)",
        homepage=HOMEPAGE,
        license=(
            "GDACS data are free through the public APIs; attribution requested as “Global Disaster Awareness and "
            f"Coordination System, GDACS”. Terms of use, March 2025: {TERMS}."
        ),
        description=(
            "Keyless GeoJSON event feed filtered to Kazakhstan and all GDACS alert levels. GDACS notifications and "
            "impact estimates are model outputs, may be incomplete or erroneous, and do not replace official MES alerts."
        ),
        used_for=["Линза событий GDACS по регионам", "Слой бедствий", "Тосты недавних событий"],
    )

    def fetch(self, force: bool = False) -> None:
        # Stop at the first short page.  Offline mode reads the same cached
        # pages, so a complete online fetch is deterministic and self-checking.
        for page in range(1, 21):
            rel = f"events-{AS_OF}-page-{page:03d}.json"
            path = self.download(page_url(page), rel, force=force)
            document = json.loads(path.read_text(encoding="utf-8"))
            features = document.get("features") if isinstance(document, dict) else None
            if not isinstance(features, list):
                raise ValueError(f"GDACS page {page}: expected features array")
            if len(features) < PAGE_SIZE:
                return
        raise RuntimeError("GDACS Kazakhstan query exceeded 20 pages; narrow or paginate the source deliberately")

    def process(self) -> dict:
        pages = []
        for page in range(1, 21):
            path = self.raw_dir / f"events-{AS_OF}-page-{page:03d}.json"
            if not path.exists():
                if page == 1:
                    raise FileNotFoundError(f"missing {path}; run pipeline fetch kz_disasters")
                break
            document = json.loads(path.read_text(encoding="utf-8"))
            pages.append(document)
            if len(document.get("features", [])) < PAGE_SIZE:
                break
        result = parse_pages(pages, as_of=AS_OF)
        # Guard against accidentally processing a partial cache ending on a
        # full page.
        if len(pages[-1].get("features", [])) >= PAGE_SIZE:
            raise ValueError("GDACS cache is incomplete: the final cached page is full")
        return result
