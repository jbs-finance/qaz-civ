"""Kazakhstan settlements from Geofabrik's free OSM shapefile export.

The pipeline intentionally has no shapefile dependency. The free export's
``gis_osm_places_free_1`` layer contains Point records and a small dBase table,
so the minimal readers below cover exactly that published shape.
"""

from __future__ import annotations

import datetime as dt
import struct
import zipfile
import zlib

from ..core.source import Source, SourceInfo


URL = "https://download.geofabrik.de/asia/kazakhstan-latest-free.shp.zip"
ARCHIVE = "kazakhstan-latest-free.shp.zip"
PBF_URL = "https://download.geofabrik.de/asia/kazakhstan-latest.osm.pbf"
PBF = "kazakhstan-latest.osm.pbf"
LAYER = "gis_osm_places_free_1"
LANDUSE_LAYER = "gis_osm_landuse_a_free_1"
WATER_LAYER = "gis_osm_water_a_free_1"
WATERWAYS_LAYER = "gis_osm_waterways_free_1"
KINDS = {"city", "town", "village"}
CONTROL_LOCALITIES = {"Восточный Коунрад"}
MAX_PBF_BLOCK_SIZE = 32 * 1024 * 1024
MAX_PBF_HEADER_SIZE = 64 * 1024


def _members(zf: zipfile.ZipFile, layer=LAYER) -> dict[str, str]:
    out = {}
    for suffix in (".shp", ".dbf", ".cpg"):
        matches = [n for n in zf.namelist() if n.lower().endswith(f"{layer}{suffix}")]
        if suffix != ".cpg" and len(matches) != 1:
            raise ValueError(f"expected one {layer}{suffix} in Geofabrik archive, got {len(matches)}")
        if matches:
            out[suffix] = matches[0]
    return out


def _dbf_rows(data: bytes, encoding: str = "utf-8"):
    """Read character and numeric fields from one dBase III table."""
    if len(data) < 33:
        raise ValueError("truncated DBF header")
    count = struct.unpack_from("<I", data, 4)[0]
    header_len, record_len = struct.unpack_from("<HH", data, 8)
    fields = []
    pos = 32
    while pos + 32 <= header_len and data[pos] != 0x0D:
        raw = data[pos:pos + 32]
        name = raw[:11].split(b"\0", 1)[0].decode("ascii", "replace").lower()
        fields.append((name, chr(raw[11]), raw[16]))
        pos += 32
    offset = header_len
    for _ in range(count):
        record = data[offset:offset + record_len]
        offset += record_len
        if len(record) != record_len:
            raise ValueError("truncated DBF record")
        if record[:1] == b"*":
            yield None
            continue
        row, p = {}, 1
        for name, kind, width in fields:
            raw = record[p:p + width]
            p += width
            text = raw.rstrip(b"\0 ").decode(encoding, "replace").strip()
            if kind in "NFI" and text:
                try:
                    row[name] = int(text) if "." not in text else float(text)
                except ValueError:
                    row[name] = None
            else:
                row[name] = text or None
        yield row


def _shp_points(data: bytes):
    """Read Point records from an ESRI shapefile, yielding None for null shapes."""
    if len(data) < 100 or struct.unpack_from(">I", data, 0)[0] != 9994:
        raise ValueError("invalid shapefile header")
    pos = 100
    while pos < len(data):
        if len(data) - pos < 8:
            raise ValueError("truncated shapefile record header")
        _number, words = struct.unpack_from(">II", data, pos)
        pos += 8
        size = words * 2
        if size < 4 or size > len(data) - pos:
            raise ValueError("truncated shapefile record")
        record = data[pos:pos + size]
        pos += size
        shape_type = struct.unpack_from("<I", record, 0)[0]
        if shape_type == 0:
            yield None
        elif shape_type == 1 and len(record) >= 20:
            yield struct.unpack_from("<dd", record, 4)
        else:
            raise ValueError(f"unexpected shape type {shape_type} in places point layer")


def _shp_polygons(data: bytes):
    """Read Polygon records as rings of lon/lat points."""
    if len(data) < 100 or struct.unpack_from(">I", data, 0)[0] != 9994:
        raise ValueError("invalid shapefile header")
    pos = 100
    while pos < len(data):
        if len(data) - pos < 8:
            raise ValueError("truncated shapefile record header")
        _number, words = struct.unpack_from(">II", data, pos)
        pos += 8
        size = words * 2
        if size < 4 or size > len(data) - pos:
            raise ValueError("truncated shapefile record")
        record = data[pos:pos + size]
        pos += size
        shape_type = struct.unpack_from("<I", record, 0)[0]
        if shape_type == 0:
            yield None
            continue
        if shape_type != 5 or len(record) < 44:
            raise ValueError(f"unexpected shape type {shape_type} in landuse polygon layer")
        parts_count, points_count = struct.unpack_from("<II", record, 36)
        if parts_count > (len(record) - 44) // 4:
            raise ValueError("shapefile parts exceed polygon record")
        parts = list(struct.unpack_from(f"<{parts_count}I", record, 44))
        start = 44 + 4 * parts_count
        if points_count > (len(record) - start) // 16:
            raise ValueError("shapefile points exceed polygon record")
        if points_count == 0:
            yield []
            continue
        if not parts_count or parts[0] != 0 or any(a >= b for a, b in zip(parts, parts[1:])) or parts[-1] >= points_count:
            raise ValueError("invalid shapefile polygon part offsets")
        points = [struct.unpack_from("<dd", record, start + i * 16) for i in range(points_count)]
        ends = parts[1:] + [points_count]
        yield [points[a:b] for a, b in zip(parts, ends)]


def _shp_lines(data: bytes):
    """Read PolyLine records as independent lon/lat parts."""
    if len(data) < 100 or struct.unpack_from(">I", data, 0)[0] != 9994:
        raise ValueError("invalid shapefile header")
    pos = 100
    while pos < len(data):
        if len(data) - pos < 8:
            raise ValueError("truncated shapefile record header")
        _number, words = struct.unpack_from(">II", data, pos)
        pos += 8
        size = words * 2
        if size < 4 or size > len(data) - pos:
            raise ValueError("truncated shapefile record")
        record = data[pos:pos + size]
        pos += size
        shape_type = struct.unpack_from("<I", record, 0)[0]
        if shape_type == 0:
            yield []
            continue
        if shape_type != 3 or len(record) < 44:
            raise ValueError(f"unexpected shape type {shape_type} in waterways line layer")
        parts_count, points_count = struct.unpack_from("<II", record, 36)
        parts = list(struct.unpack_from(f"<{parts_count}I", record, 44))
        start = 44 + 4 * parts_count
        if points_count > (len(record) - start) // 16:
            raise ValueError("shapefile points exceed line record")
        if points_count == 0:
            yield []
            continue
        if not parts_count or parts[0] != 0 or any(a >= b for a, b in zip(parts, parts[1:])) or parts[-1] >= points_count:
            raise ValueError("invalid shapefile line part offsets")
        points = [struct.unpack_from("<dd", record, start + i * 16) for i in range(points_count)]
        yield [points[a:b] for a, b in zip(parts, parts[1:] + [points_count])]


# Stable OSM ids are pinned so another lake with the same local name can never be
# selected by accident. The eastern South Aral remnant is the intermittent
# natural=water polygon inside OSM's named East Aral tidal-flat outline.
WATER_FEATURES = {
    3987743: ("Caspian Sea", "Каспийское море", False),
    8728779: ("North Aral Sea", "Северное Аральское море", True),
    5901404: ("West Aral Sea", "Западная часть Южного Арала", True),
    164694940: ("East Aral Sea", "Восточная часть Южного Арала", True),
    19025268: ("Lake Balkhash", "Балхаш", True),
    35889: ("Alakol", "Алаколь", True),
    1660939: ("Lake Sasykkol", "Сасыкколь", True),
    35913: ("Lake Zaysan", "Зайсан", True),
    146505: ("Kapchagay Reservoir", "Капшагайское водохранилище", True),
    403288: ("Lake Tengiz", "Тенгиз", True),
    2860201: ("Shardara Reservoir", "Шардаринское водохранилище", True),
    1204368: ("Bukhtarma Reservoir", "Бухтарминское водохранилище", True),
}

RIVER_ALIASES = {
    "Ертіс": "Иртыш", "Иртыш": "Иртыш",
    "Сырдария": "Сырдарья", "Сырдарья": "Сырдарья",
    "Іле": "Или", "Или": "Или",
    "Жайық": "Урал", "Урал": "Урал",
    "Есіл": "Ишим", "Ишим": "Ишим",
    "Тобол": "Тобол", "Чу": "Чу", "Шу": "Чу",
}


def read_geography(path) -> dict:
    """Read the pinned water polygons and named main-river segments."""
    with zipfile.ZipFile(path) as zf:
        water_members = _members(zf, WATER_LAYER)
        encoding = "utf-8"
        if ".cpg" in water_members:
            encoding = zf.read(water_members[".cpg"]).decode("ascii", "replace").strip() or encoding
        water_rows = list(_dbf_rows(zf.read(water_members[".dbf"]), encoding))
        water_shapes = list(_shp_polygons(zf.read(water_members[".shp"])))
        line_members = _members(zf, WATERWAYS_LAYER)
        line_rows = list(_dbf_rows(zf.read(line_members[".dbf"]), encoding))
        line_shapes = list(_shp_lines(zf.read(line_members[".shp"])))
    if len(water_rows) != len(water_shapes) or len(line_rows) != len(line_shapes):
        raise ValueError("Geofabrik geography SHP/DBF row mismatch")

    water = []
    for row, rings in zip(water_rows, water_shapes):
        if not row or not rings or not row.get("osm_id"):
            continue
        osm_id = int(row["osm_id"])
        if osm_id not in WATER_FEATURES:
            continue
        source_name, name_ru, render = WATER_FEATURES[osm_id]
        # Geofabrik can contain a way and a relation with the same numeric id.
        # The selected named feature is always the largest matching geometry.
        water.append({"osm_id": osm_id, "source_name": source_name, "name_ru": name_ru,
                      "render": render, "fclass": row.get("fclass"), "rings": rings})
    selected = {}
    for feature in water:
        key = feature["osm_id"]
        if key not in selected or sum(map(len, feature["rings"])) > sum(map(len, selected[key]["rings"])):
            selected[key] = feature
    missing = sorted(set(WATER_FEATURES) - set(selected))
    if missing:
        raise ValueError(f"Geofabrik water features missing: {missing}")

    rivers = []
    for row, parts in zip(line_rows, line_shapes):
        if not row or row.get("fclass") != "river" or row.get("name") not in RIVER_ALIASES:
            continue
        for line in parts:
            if len(line) >= 2:
                rivers.append({"name": RIVER_ALIASES[row["name"]], "osm_id": str(row.get("osm_id")), "line": line})
    return {"water": list(selected.values()), "rivers": rivers}


def _centroid(rings):
    area2 = cx = cy = 0.0
    for ring in rings or []:
        for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
            cross = x0 * y1 - x1 * y0
            area2 += cross
            cx += (x0 + x1) * cross
            cy += (y0 + y1) * cross
    if abs(area2) < 1e-12:
        points = [point for ring in (rings or []) for point in ring]
        return (sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points)) if points else None
    return cx / (3 * area2), cy / (3 * area2)


def _varint(data: bytes, pos: int) -> tuple[int, int]:
    value = 0
    for shift in range(0, 70, 7):
        if pos >= len(data):
            raise ValueError("truncated protobuf varint")
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, pos
    raise ValueError("protobuf varint is too long")


def _fields(data: bytes):
    pos = 0
    while pos < len(data):
        key, pos = _varint(data, pos)
        number, wire = key >> 3, key & 7
        if wire == 0:
            value, pos = _varint(data, pos)
        elif wire == 1:
            if len(data) - pos < 8:
                raise ValueError("truncated protobuf fixed64 field")
            value, pos = data[pos:pos + 8], pos + 8
        elif wire == 2:
            size, pos = _varint(data, pos)
            if size > len(data) - pos:
                raise ValueError("truncated protobuf length-delimited field")
            value, pos = data[pos:pos + size], pos + size
        elif wire == 5:
            if len(data) - pos < 4:
                raise ValueError("truncated protobuf fixed32 field")
            value, pos = data[pos:pos + 4], pos + 4
        else:
            raise ValueError(f"unsupported protobuf wire type {wire}")
        yield number, wire, value


def _packed(data: bytes):
    pos = 0
    while pos < len(data):
        value, pos = _varint(data, pos)
        yield value


def _zigzag(value: int) -> int:
    return (value >> 1) ^ -(value & 1)


def _blob(blob: bytes) -> bytes:
    raw = compressed = raw_size = None
    for number, _wire, value in _fields(blob):
        if number == 1:
            raw = value
        elif number == 2:
            raw_size = value
        elif number == 3:
            compressed = value
    if raw is not None:
        if len(raw) > MAX_PBF_BLOCK_SIZE:
            raise ValueError("OSM PBF raw blob exceeds 32 MiB")
        return raw
    if compressed is not None:
        if raw_size is not None and raw_size > MAX_PBF_BLOCK_SIZE:
            raise ValueError("OSM PBF uncompressed blob exceeds 32 MiB")
        decoder = zlib.decompressobj()
        data = decoder.decompress(compressed, MAX_PBF_BLOCK_SIZE + 1)
        if len(data) > MAX_PBF_BLOCK_SIZE or decoder.unconsumed_tail:
            raise ValueError("OSM PBF uncompressed blob exceeds 32 MiB")
        data += decoder.flush(MAX_PBF_BLOCK_SIZE + 1 - len(data))
        if len(data) > MAX_PBF_BLOCK_SIZE:
            raise ValueError("OSM PBF uncompressed blob exceeds 32 MiB")
        if raw_size is not None and len(data) != raw_size:
            raise ValueError("OSM PBF uncompressed blob size mismatch")
        return data
    raise ValueError("unsupported OSM PBF blob compression")


def _dense_tags(message: bytes, strings: list[str], wanted: set[int], out: dict[int, dict]):
    ids, keys = [], []
    for number, _wire, value in _fields(message):
        if number == 1:
            ids = list(_packed(value))
        elif number == 10:
            keys = list(_packed(value))
    absolute, key_pos = 0, 0
    for delta in ids:
        absolute += _zigzag(delta)
        tags = {}
        while key_pos < len(keys) and keys[key_pos] != 0:
            key = strings[keys[key_pos]]
            value = strings[keys[key_pos + 1]]
            key_pos += 2
            if absolute in wanted and key in {"name", "name:ru", "name:kk", "name:en", "place", "population", "population:date", "population:source"}:
                tags[key] = value
        key_pos += 1
        if absolute in wanted:
            out[absolute] = tags


def _way_tags(message: bytes, strings: list[str], wanted: set[int], out: dict[int, dict]):
    way_id = None
    keys, values = [], []
    for number, _wire, value in _fields(message):
        if number == 1:
            way_id = value
        elif number == 2:
            keys = list(_packed(value))
        elif number == 3:
            values = list(_packed(value))
    if way_id not in wanted:
        return
    out[way_id] = {strings[k]: strings[v] for k, v in zip(keys, values)
                   if strings[k] in {"name", "name:ru", "name:kk", "name:en", "old_name", "landuse"}}


def pbf_tags(path, wanted: set[int], wanted_ways: set[int] | None = None) -> tuple[dict[int, dict], dict[int, dict]]:
    """Read selected node tags directly from an OSM PBF, without third-party protobuf code."""
    out, ways = {}, {}
    wanted_ways = wanted_ways or set()
    with open(path, "rb") as fh:
        while True:
            head = fh.read(4)
            if not head:
                break
            if len(head) != 4:
                raise ValueError("truncated OSM PBF block header")
            header_size = struct.unpack(">I", head)[0]
            if header_size > MAX_PBF_HEADER_SIZE:
                raise ValueError("OSM PBF blob header exceeds 64 KiB")
            header = fh.read(header_size)
            if len(header) != header_size:
                raise ValueError("truncated OSM PBF blob header")
            kind, size = None, None
            for number, _wire, value in _fields(header):
                if number == 1:
                    kind = value.decode("ascii")
                elif number == 3:
                    size = value
            if size is None:
                raise ValueError("OSM PBF blob header has no size")
            if size > MAX_PBF_BLOCK_SIZE:
                raise ValueError("OSM PBF blob exceeds 32 MiB")
            blob = fh.read(size)
            if len(blob) != size:
                raise ValueError("truncated OSM PBF blob")
            payload = _blob(blob)
            if len(payload) > MAX_PBF_BLOCK_SIZE:
                raise ValueError("OSM PBF uncompressed blob exceeds 32 MiB")
            if kind != "OSMData":
                continue
            strings, groups = [], []
            for number, _wire, value in _fields(payload):
                if number == 1:
                    strings = [v.decode("utf-8") for n, _w, v in _fields(value) if n == 1]
                elif number == 2:
                    groups.append(value)
            for group in groups:
                for number, _wire, value in _fields(group):
                    if number == 2:
                        _dense_tags(value, strings, wanted, out)
                    elif number == 3:
                        _way_tags(value, strings, wanted_ways, ways)
            if len(out) == len(wanted) and len(ways) == len(wanted_ways):
                break
    return out, ways


TRANSPORT_KEYS = {"railway", "usage", "service", "highway", "name", "ref"}


def _transport_way(message: bytes, strings: list[str]):
    """Return a selected transport way's tags and node ids, or None.

    This deliberately reads only ``railway=rail`` and the three road classes
    needed by the map.  It is a small, bounded stdlib PBF reader rather than a
    second downloader or an Overpass query.
    """
    way_id = None
    keys = values = refs = []
    for number, _wire, value in _fields(message):
        if number == 1:
            way_id = value
        elif number == 2:
            keys = list(_packed(value))
        elif number == 3:
            values = list(_packed(value))
        elif number == 8:
            refs = list(_packed(value))
    tags = {strings[k]: strings[v] for k, v in zip(keys, values) if strings[k] in TRANSPORT_KEYS}
    # ``usage`` is not mapped uniformly on Kazakhstan's through lines. Extract
    # every non-service railway=rail way; the builder selects main, branch and
    # connected untagged components after it can inspect network topology.
    rail = tags.get("railway") == "rail" and tags.get("service") is None
    road = tags.get("highway") in {"motorway", "trunk", "primary"}
    if not (rail or road) or len(refs) < 2:
        return None
    absolute, nodes = 0, []
    for delta in refs:
        absolute += _zigzag(delta)
        nodes.append(absolute)
    return {"id": int(way_id), "kind": "rail" if rail else "road", "tags": tags, "nodes": nodes}


def _dense_coordinates(message: bytes, wanted: set[int], granularity: int, lat_offset: int, lon_offset: int, out: dict[int, tuple[float, float]]):
    ids = lats = lons = []
    for number, _wire, value in _fields(message):
        if number == 1:
            ids = list(_packed(value))
        elif number == 8:
            lats = list(_packed(value))
        elif number == 9:
            lons = list(_packed(value))
    if not (len(ids) == len(lats) == len(lons)):
        raise ValueError("OSM PBF DenseNodes coordinate lengths differ")
    node = lat = lon = 0
    for di, dla, dlo in zip(ids, lats, lons):
        node += _zigzag(di); lat += _zigzag(dla); lon += _zigzag(dlo)
        if node in wanted:
            out[node] = ((lon_offset + granularity * lon) * 1e-9, (lat_offset + granularity * lat) * 1e-9)


def pbf_transport(path) -> dict:
    """Extract Kazakhstan's selected OSM rail and principal-road ways.

    PBF writes nodes before ways.  We therefore make two streaming passes: the
    first keeps only selected way ids and references, the second retains only
    coordinates of their nodes.  Peak memory is proportional to the transport
    network, not to all OSM nodes in Kazakhstan.
    """
    selected = []
    wanted_nodes = set()

    def blocks():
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
                if len(header) != header_size:
                    raise ValueError("truncated OSM PBF blob header")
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

    for payload in blocks():
        strings, groups = [], []
        for number, _wire, value in _fields(payload):
            if number == 1:
                strings = [v.decode("utf-8") for n, _w, v in _fields(value) if n == 1]
            elif number == 2:
                groups.append(value)
        for group in groups:
            for number, _wire, value in _fields(group):
                if number == 3:
                    rec = _transport_way(value, strings)
                    if rec:
                        selected.append(rec); wanted_nodes.update(rec["nodes"])

    coords = {}
    for payload in blocks():
        strings, groups, granularity, lat_offset, lon_offset = [], [], 100, 0, 0
        for number, _wire, value in _fields(payload):
            if number == 2: groups.append(value)
            elif number == 17: granularity = value
            elif number == 19: lat_offset = _zigzag(value)
            elif number == 20: lon_offset = _zigzag(value)
        for group in groups:
            for number, _wire, value in _fields(group):
                if number == 2:
                    _dense_coordinates(value, wanted_nodes, granularity, lat_offset, lon_offset, coords)
    if len(coords) < len(wanted_nodes) * .98:
        raise ValueError(f"OSM PBF transport nodes missing: {len(wanted_nodes) - len(coords)} of {len(wanted_nodes)}")
    lines = []
    for rec in selected:
        pairs = [(n, coords[n]) for n in rec.pop("nodes") if n in coords]
        points = [point for _node, point in pairs]
        if len(points) >= 2:
            # Keep the OSM node ids alongside coordinates.  Rail builders use
            # shared ids as protected junctions, so line simplification cannot
            # erase a branch connection that occurs inside another OSM way.
            lines.append({**rec, "nodes": [node for node, _point in pairs], "points": points})
    return {"roads": [x for x in lines if x["kind"] == "road"], "rail": [x for x in lines if x["kind"] == "rail"]}


def read_places(path, pbf_path=None) -> list[dict]:
    with zipfile.ZipFile(path) as zf:
        members = _members(zf)
        encoding = "utf-8"
        if ".cpg" in members:
            declared = zf.read(members[".cpg"]).decode("ascii", "replace").strip()
            if declared:
                encoding = declared
        rows = list(_dbf_rows(zf.read(members[".dbf"]), encoding))
        points = list(_shp_points(zf.read(members[".shp"])))
        landuse_members = _members(zf, LANDUSE_LAYER)
        landuse_rows = list(_dbf_rows(zf.read(landuse_members[".dbf"]), encoding))
        landuse_shapes = list(_shp_polygons(zf.read(landuse_members[".shp"])))
    if len(rows) != len(points):
        raise ValueError(f"places SHP/DBF row mismatch: {len(points)} != {len(rows)}")
    node_ids = {int(r["osm_id"]) for r in rows if r and r.get("osm_id")}
    unnamed_residential = {int(r["osm_id"]) for r in landuse_rows
                           if r and r.get("fclass") == "residential" and not r.get("name")}
    tag_rows, way_tags = pbf_tags(pbf_path, node_ids, unnamed_residential) if pbf_path else ({}, {})
    places = []
    for row, point in zip(rows, points):
        if not row or not point or row.get("fclass") not in KINDS or not row.get("name"):
            continue
        tags = tag_rows.get(int(row["osm_id"]), {})
        population = tags.get("population", row.get("population"))
        try:
            population = float(str(population).replace(" ", ""))
        except (TypeError, ValueError):
            population = None
        if not isinstance(population, (int, float)) or population <= 0:
            population = None
        places.append({
            "id": str(row.get("osm_id")), "type": row["fclass"],
            "name": tags.get("name") or row["name"], "name_ru": tags.get("name:ru") or row.get("name_ru"),
            "name_kk": tags.get("name:kk"), "name_en": tags.get("name:en"),
            "lon": point[0], "lat": point[1],
            "population": round(population) if population is not None else None,
            "population_date": tags.get("population:date") or row.get("population_date") or row.get("pop_date"),
            "population_source": tags.get("population:source") or row.get("population_source") or row.get("pop_source"),
        })
    # The owner's Балхаш control list includes a named residential quarter that
    # OSM maps as a polygon, not place=*. Preserve that published classification
    # as `locality`; do not pretend it is a village or attach population.
    for row, rings in zip(landuse_rows, landuse_shapes):
        tags = way_tags.get(int(row["osm_id"]), {}) if row and row.get("osm_id") else {}
        display = tags.get("name:ru") or row.get("name") or tags.get("name") or tags.get("old_name")
        if not row or row.get("fclass") != "residential" or display not in CONTROL_LOCALITIES:
            continue
        point = _centroid(rings)
        if point:
            places.append({"id": f"way-{row['osm_id']}", "type": "locality", "name": tags.get("name") or display,
                           "name_ru": display, "name_kk": tags.get("name:kk"), "name_en": tags.get("name:en"),
                           "lon": point[0], "lat": point[1], "population": None,
                           "population_date": None, "population_source": None})
    return places


class KazakhstanOsmPlaces(Source):
    info = SourceInfo(
        id="kz_osm_places",
        title="OpenStreetMap Kazakhstan settlements and transport, Geofabrik exports",
        publisher="Geofabrik GmbH and OpenStreetMap contributors",
        homepage="https://download.geofabrik.de/asia/kazakhstan.html",
        license="Open Data Commons Open Database License 1.0 (ODbL), © участники OpenStreetMap; производные данные карты (границы, пункты) распространяются под ODbL: https://www.openstreetmap.org/copyright",
        description="Точки OSM place=city, town, village, актуальные контуры крупных водоёмов и линии основных "
        "рек из свободной выгрузки Geofabrik, а также motorway, trunk, primary и railway=rail "
        "с любым usage, но без service, из PBF выгрузки Geofabrik, а также опубликованный "
        "контур жилого района Восточный Коунрад из слоя landuse=residential. "
        "Название на карте берётся из опубликованного кириллического name:kk или name:ru, затем из name; "
        "латиница используется только при отсутствии кириллического варианта. Русское и английское имена сохраняются отдельно. Население показывается "
        "только при наличии тега population, без заполнения пропусков.",
        used_for=["Точки и подписи всех городов, посёлков и сёл при приближении",
                  "Актуальные контуры Арала, Балхаша и других крупных водоёмов", "Основные реки",
                  "Железные дороги и основные автодороги Казахстана"],
    )

    def fetch(self, force=False):
        self.download(URL, ARCHIVE, force=force, expect_binary=True)
        self.download(PBF_URL, PBF, force=force, expect_binary=True)

    def process(self):
        path = self.raw_dir / ARCHIVE
        places = read_places(path, self.raw_dir / PBF)
        geography = read_geography(path)
        if len(places) < 1000:
            raise ValueError(f"expected at least 1000 OSM settlements, got {len(places)}")
        retrieved = dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).date().isoformat()
        transport = pbf_transport(self.raw_dir / PBF)
        if not transport["rail"] or not transport["roads"]:
            raise ValueError("OSM transport extraction returned no rail or principal roads")
        return {
            "vintage": f"Geofabrik latest export retrieved {retrieved}",
            "_files": [ARCHIVE, PBF], "places": places, "transport": transport, **geography,
        }
