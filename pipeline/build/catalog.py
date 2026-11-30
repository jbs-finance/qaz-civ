"""sources.json – the Almanac's bibliography, generated from the registry + manifests.

Each source cites only the raw files its latest process() used (interim "files"),
or every manifest entry if it did not say.
"""

from ..core.country import capabilities_document
from ..core.fetch import read_manifest
from ..core.store import load_interim_payload, write_web
from ..sources import SOURCES

REQUIRES: list[str] = []
PRODUCES = ["sources.json", "capabilities.json"]
RUN_LAST = True


def build(country_id: str = "kz", source_ids=None) -> None:
    out = []
    selected = set(source_ids) if source_ids is not None else None
    sources = [s for s in SOURCES if s.id in selected] if selected is not None else [
        s for s in SOURCES if (s.id.startswith("kz_")) == (country_id == "kz")
    ]
    for s in sources:
        try:
            payload = load_interim_payload(s.id)
        except FileNotFoundError:
            payload = {}
        manifest = read_manifest(s.id)
        used = payload.get("files")  # raw files the latest process() said it used, else cite them all
        names = sorted(manifest) if used is None else [f for f in sorted(used) if f in manifest]
        if used is not None and len(names) < len(used):
            print(f"    ! {s.id}: {len(used) - len(names)} used file(s) missing from manifest")
        files = [
            {"file": name, "url": m["url"], "retrieved": m["retrieved"], "sha256": m["sha256"], "bytes": m["bytes"]}
            for name in names
            for m in [manifest[name]]
        ]
        vintage = payload.get("vintage")
        out.append({**s.info.to_dict(), "vintage": vintage, "files": files})
    write_web("sources.json", out)
    write_web("capabilities.json", capabilities_document(country_id))
