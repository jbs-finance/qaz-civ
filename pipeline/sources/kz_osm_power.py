"""Power plants, high voltage grid and substations from the Geofabrik OSM PBF.

The reader is deliberately small and standard library only.  It retains only
the tags and node references needed by this public map.  It does not attempt to
model electricity flows or infer missing capacity.
"""

from __future__ import annotations

import datetime as dt
from collections import defaultdict

from ..core.source import Source, SourceInfo
from .kz_osm_places import (
    PBF_URL, PBF, _blob, _fields, _packed, _zigzag, MAX_PBF_BLOCK_SIZE,
    MAX_PBF_HEADER_SIZE,
)

import struct


KEEP_TAGS = {
    "name", "name:ru", "power", "plant:source", "plant:output:electricity",
    "generator:source", "generator:output:electricity", "voltage", "substation",
    "landuse", "industrial", "man_made", "resource", "mine", "mineral",
}


def _tags(keys, values, strings):
    return {strings[k]: strings[v] for k, v in zip(keys, values) if strings[k] in KEEP_TAGS}


def _wanted(tags: dict, mode: str) -> bool:
    if mode == "power":
        return tags.get("power") in {"plant", "line", "substation"}
    return (tags.get("landuse") in {"quarry", "military"} or
            tags.get("man_made") == "mineshaft" or tags.get("industrial") == "mine")


def _primitive(message: bytes, strings: list[str], kind: str, mode: str):
    ident = None
    keys = values = refs = roles = member_types = []
    for number, _wire, value in _fields(message):
        if number == 1:
            ident = _zigzag(value) if kind == "node" else value
        elif number == 2:
            keys = list(_packed(value))
        elif number == 3:
            values = list(_packed(value))
        elif number == 8 and kind == "way":
            refs = list(_packed(value))
        elif number == 8 and kind == "relation":
            roles = list(_packed(value))
        elif number == 9 and kind == "relation":
            refs = list(_packed(value))
        elif number == 10 and kind == "relation":
            member_types = list(_packed(value))
    tags = _tags(keys, values, strings)
    if not _wanted(tags, mode):
        return None
    absolute = 0
    members = []
    for pos, delta in enumerate(refs):
        absolute += _zigzag(delta)
        if kind == "way":
            members.append(absolute)
        elif pos < len(member_types) and member_types[pos] == 1:
            role = strings[roles[pos]] if pos < len(roles) else ""
            members.append((absolute, role))
    return {"id": int(ident), "kind": kind, "tags": tags,
            "nodes": members if kind == "way" else [],
            "ways": members if kind == "relation" else []}


def _dense_features(message: bytes, strings: list[str], mode: str):
    ids = lats = lons = key_values = []
    for number, _wire, value in _fields(message):
        if number == 1: ids = list(_packed(value))
        elif number == 8: lats = list(_packed(value))
        elif number == 9: lons = list(_packed(value))
        elif number == 10: key_values = list(_packed(value))
    if not (len(ids) == len(lats) == len(lons)):
        raise ValueError("OSM PBF DenseNodes coordinate lengths differ")
    ident = lat = lon = 0
    pos = 0
    for di, dla, dlo in zip(ids, lats, lons):
        ident += _zigzag(di); lat += _zigzag(dla); lon += _zigzag(dlo)
        keys, values = [], []
        while pos < len(key_values) and key_values[pos] != 0:
            if pos + 1 >= len(key_values):
                raise ValueError("OSM PBF DenseNodes tags are truncated")
            keys.append(key_values[pos]); values.append(key_values[pos + 1]); pos += 2
        pos += 1
        tags = _tags(keys, values, strings)
        if _wanted(tags, mode):
            yield {"id": ident, "kind": "node", "tags": tags, "nodes": [], "ways": [],
                   "raw_lat": lat, "raw_lon": lon}


def _blocks(path):
    with open(path, "rb") as fh:
        while True:
            head = fh.read(4)
            if not head:
                return
            if len(head) != 4:
                raise ValueError("truncated OSM PBF block header")
            header_size = struct.unpack(">I", head)[0]
            if header_size > MAX_PBF_HEADER_SIZE:
                raise ValueError("OSM PBF blob header exceeds 64 KiB")
            header = fh.read(header_size)
            kind = size = None
            for number, _wire, value in _fields(header):
                if number == 1: kind = value.decode("ascii")
                elif number == 3: size = value
            if size is None or size > MAX_PBF_BLOCK_SIZE:
                raise ValueError("OSM PBF blob header has invalid size")
            blob = fh.read(size)
            if len(blob) != size:
                raise ValueError("truncated OSM PBF blob")
            if kind == "OSMData":
                yield _blob(blob)


def _payload(payload):
    strings, groups, granularity, lat_offset, lon_offset = [], [], 100, 0, 0
    for number, _wire, value in _fields(payload):
        if number == 1:
            strings = [v.decode("utf-8") for n, _w, v in _fields(value) if n == 1]
        elif number == 2: groups.append(value)
        elif number == 17: granularity = value
        elif number == 19: lat_offset = _zigzag(value)
        elif number == 20: lon_offset = _zigzag(value)
    return strings, groups, granularity, lat_offset, lon_offset


def extract_features(path, mode: str) -> list[dict]:
    """Extract selected tagged nodes, ways and multipolygon relations."""
    if mode not in {"power", "landuse"}:
        raise ValueError(f"unknown OSM extraction mode {mode!r}")
    selected = []
    relation_ways = set()
    for payload in _blocks(path):
        strings, groups, granularity, lat_offset, lon_offset = _payload(payload)
        for group in groups:
            for number, _wire, value in _fields(group):
                if number == 2:
                    for rec in _dense_features(value, strings, mode):
                        rec["point"] = ((lon_offset + granularity * rec.pop("raw_lon")) * 1e-9,
                                        (lat_offset + granularity * rec.pop("raw_lat")) * 1e-9)
                        selected.append(rec)
                elif number == 3:
                    rec = _primitive(value, strings, "way", mode)
                    if rec: selected.append(rec)
                elif number == 4:
                    rec = _primitive(value, strings, "relation", mode)
                    if rec:
                        selected.append(rec)
                        relation_ways.update(w for w, _role in rec["ways"])

    # Relations often carry the tags while their member ways do not.  Retain
    # those member geometries in a second streaming pass.
    member_ways = {}
    wanted_nodes = {n for rec in selected for n in rec.get("nodes", [])}
    for payload in _blocks(path):
        strings, groups, *_ = _payload(payload)
        for group in groups:
            for number, _wire, value in _fields(group):
                if number != 3:
                    continue
                ident = None
                refs = []
                for field, _w, raw in _fields(value):
                    if field == 1: ident = raw
                    elif field == 8: refs = list(_packed(raw))
                if ident not in relation_ways:
                    continue
                absolute, nodes = 0, []
                for delta in refs:
                    absolute += _zigzag(delta); nodes.append(absolute)
                member_ways[int(ident)] = nodes
                wanted_nodes.update(nodes)

    coords = {}
    for payload in _blocks(path):
        _strings, groups, granularity, lat_offset, lon_offset = _payload(payload)
        for group in groups:
            for number, _wire, value in _fields(group):
                if number != 2:
                    continue
                ids = lats = lons = []
                for field, _w, raw in _fields(value):
                    if field == 1: ids = list(_packed(raw))
                    elif field == 8: lats = list(_packed(raw))
                    elif field == 9: lons = list(_packed(raw))
                ident = lat = lon = 0
                for di, dla, dlo in zip(ids, lats, lons):
                    ident += _zigzag(di); lat += _zigzag(dla); lon += _zigzag(dlo)
                    if ident in wanted_nodes:
                        coords[ident] = ((lon_offset + granularity * lon) * 1e-9,
                                         (lat_offset + granularity * lat) * 1e-9)

    for rec in selected:
        if rec["kind"] == "way":
            rec["lines"] = [[coords[n] for n in rec.pop("nodes") if n in coords]]
        elif rec["kind"] == "relation":
            rec["lines"] = [[coords[n] for n in member_ways.get(w, []) if n in coords]
                            for w, role in rec.pop("ways") if role != "inner"]
    return [rec for rec in selected if rec.get("point") or any(len(x) >= 2 for x in rec.get("lines", []))]


class KazakhstanOsmPower(Source):
    info = SourceInfo(
        id="kz_osm_power",
        title="OpenStreetMap Kazakhstan power infrastructure",
        publisher="Geofabrik GmbH and OpenStreetMap contributors",
        homepage="https://download.geofabrik.de/asia/kazakhstan.html",
        license="Open Data Commons Open Database License 1.0 (ODbL), © участники OpenStreetMap; https://www.openstreetmap.org/copyright",
        description="Объекты power=plant, power=line и power=substation из полной PBF выгрузки Казахстана. Значения мощности и напряжения публикуются только при наличии соответствующего тега OSM.",
        used_for=["Электростанции с опубликованной мощностью", "Линии электропередачи от 220 кВ", "Подстанции от 220 кВ"],
    )

    def fetch(self, force=False):
        if not force:
            try:
                self.reuse_cached(PBF, "kz_osm_places")
                return
            except FileNotFoundError:
                pass
        self.download(PBF_URL, PBF, force=force, expect_binary=True)

    def process(self):
        path = self.raw_dir / PBF
        retrieved = dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).date().isoformat()
        return {"vintage": f"Geofabrik latest export retrieved {retrieved}", "_files": [PBF],
                "features": extract_features(path, "power")}
