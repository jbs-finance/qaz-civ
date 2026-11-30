import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

from pipeline.sources.kz_osm_places import _dbf_rows, _shp_points, read_places


class OsmPlacesReadersTest(unittest.TestCase):
    def test_point_shapefile_reader(self):
        header = bytearray(100)
        struct.pack_into(">I", header, 0, 9994)
        record = struct.pack("<Idd", 1, 74.995, 46.8481)
        shp = bytes(header) + struct.pack(">II", 1, len(record) // 2) + record
        self.assertEqual(list(_shp_points(shp)), [(74.995, 46.8481)])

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
