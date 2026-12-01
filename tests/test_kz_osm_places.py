import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

from pipeline.build.kz_places import display_name
from pipeline.sources.kz_osm_places import (
    MAX_PBF_BLOCK_SIZE, _dbf_rows, _fields, _shp_points, _shp_polygons, pbf_tags, read_places,
)


class OsmPlacesReadersTest(unittest.TestCase):
    def test_display_name_prefers_published_cyrillic_language_variant(self):
        self.assertEqual(display_name({"name": "Байқара", "name_kk": "Baiqara", "name_ru": "Байкара"}), "Байкара")
        self.assertEqual(display_name({"name": "Koktobe", "name_kk": "Көктөбе", "name_ru": "Коктобе"}), "Көктөбе")
        self.assertEqual(display_name({"name": "Taldyqūdyq", "name_kk": None, "name_ru": None}), "Taldyqūdyq")

    def test_point_shapefile_reader(self):
        header = bytearray(100)
        struct.pack_into(">I", header, 0, 9994)
        record = struct.pack("<Idd", 1, 74.995, 46.8481)
        shp = bytes(header) + struct.pack(">II", 1, len(record) // 2) + record
        self.assertEqual(list(_shp_points(shp)), [(74.995, 46.8481)])

    def test_truncated_declared_buffers_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "length-delimited"):
            list(_fields(b"\x0a\x04ab"))

        header = bytearray(100)
        struct.pack_into(">I", header, 0, 9994)
        truncated_record = struct.pack(">II", 1, 10) + struct.pack("<I", 1)
        with self.assertRaisesRegex(ValueError, "truncated shapefile record"):
            list(_shp_points(bytes(header) + truncated_record))

        polygon = bytearray(44)
        struct.pack_into("<I", polygon, 0, 5)
        struct.pack_into("<II", polygon, 36, 1, 1)
        shp = bytes(header) + struct.pack(">II", 1, len(polygon) // 2) + polygon
        with self.assertRaisesRegex(ValueError, "parts exceed polygon record"):
            list(_shp_polygons(shp))

        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "truncated.osm.pbf"
            # BlobHeader: type="OSMData", datasize=4; the declared blob has only two bytes.
            blob_header = b"\x0a\x07OSMData\x18\x04"
            path.write_bytes(struct.pack(">I", len(blob_header)) + blob_header + b"\x0a\x00")
            with self.assertRaisesRegex(ValueError, "truncated OSM PBF blob"):
                pbf_tags(path, set())

            oversized_header = b"\x0a\x07OSMData\x18" + self._varint(MAX_PBF_BLOCK_SIZE + 1)
            path.write_bytes(struct.pack(">I", len(oversized_header)) + oversized_header)
            with self.assertRaisesRegex(ValueError, "exceeds 32 MiB"):
                pbf_tags(path, set())

    @staticmethod
    def _varint(value):
        out = bytearray()
        while value >= 0x80:
            out.append((value & 0x7f) | 0x80)
            value >>= 7
        out.append(value)
        return bytes(out)

    def test_dbf_reader_preserves_null_population(self):
        fields = [("osm_id", "N", 12), ("fclass", "C", 10), ("name", "C", 20), ("population", "N", 10)]
        header_len, record_len = 32 + 32 * len(fields) + 1, 1 + sum(f[2] for f in fields)
        data = bytearray(header_len + record_len)
        data[0] = 3
        struct.pack_into("<IHH", data, 4, 1, header_len, record_len)
        for i, (name, kind, width) in enumerate(fields):
            off = 32 + i * 32
            data[off:off + len(name)] = name.encode()
            data[off + 11] = ord(kind)
            data[off + 16] = width
        data[header_len - 1] = 0x0D
        values = ["123", "village", "Саяқ", ""]
        pos = header_len + 1
        for value, (_, _, width) in zip(values, fields):
            raw = value.encode("utf-8")
            data[pos:pos + width] = raw.ljust(width)
            pos += width
        row = list(_dbf_rows(bytes(data)))[0]
        self.assertEqual(row["name"], "Саяқ")
        self.assertIsNone(row["population"])


if __name__ == "__main__":
    unittest.main()
