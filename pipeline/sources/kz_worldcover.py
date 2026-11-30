"""ESA WorldCover 2021 rendered to a categorical RGB grid by the public Terrascope WMS."""

import struct
import zlib

from ..core.source import Source, SourceInfo

WIDTH, HEIGHT = 4200, 1500
BBOX = (46.0, 40.5, 88.0, 55.5)
FILE = "worldcover_2021_kz_4200x1500.png"
URL = (
    "https://titiler.terrascope.be/wms?service=WMS&version=1.3.0&request=GetMap"
    "&layers=esa-worldcover-map-10m-2021-v2_map&styles=&crs=EPSG%3A4326"
    f"&bbox={BBOX[1]},{BBOX[0]},{BBOX[3]},{BBOX[2]}&width={WIDTH}&height={HEIGHT}"
    "&format=image%2Fpng&time=2021-01-01"
)

# Official WorldCover 2021 Map legend palette. Exact RGB equality is intentional: interpolation would create
# colours outside this categorical legend and process() rejects them rather than guessing a class.
RGB_CLASS = {
    (0, 100, 0): 10, (255, 187, 34): 20, (255, 255, 76): 30, (240, 150, 255): 40,
    (250, 0, 0): 50, (180, 180, 180): 60, (240, 240, 240): 70, (0, 100, 200): 80,
    (0, 150, 160): 90, (0, 207, 117): 95, (250, 230, 160): 100,
}


def decode_rgb_png(data: bytes) -> tuple[int, int, bytes]:
    """Decode the non-interlaced 8-bit RGB PNG returned by Terrascope, without third-party packages."""
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("WorldCover response is not PNG")
    pos, width, height, raw = 8, None, None, bytearray()
    while pos < len(data):
        n = struct.unpack(">I", data[pos:pos + 4])[0]; typ = data[pos + 4:pos + 8]; chunk = data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if typ == b"IHDR":
            width, height, depth, colour, comp, filt, interlace = struct.unpack(">IIBBBBB", chunk)
            if (depth, colour, comp, filt, interlace) != (8, 2, 0, 0, 0):
                raise ValueError(f"unsupported WorldCover PNG format {(depth, colour, interlace)}")
        elif typ == b"IDAT": raw.extend(chunk)
        elif typ == b"IEND": break
    decoded = zlib.decompress(bytes(raw)); stride = width * 3; out = bytearray(height * stride); prev = bytearray(stride); p = 0
    for y in range(height):
        ft = decoded[p]; p += 1; row = bytearray(decoded[p:p + stride]); p += stride
        for x in range(stride):
            a = row[x - 3] if x >= 3 else 0; b = prev[x]; c = prev[x - 3] if x >= 3 else 0
            if ft == 1: row[x] = (row[x] + a) & 255
            elif ft == 2: row[x] = (row[x] + b) & 255
            elif ft == 3: row[x] = (row[x] + ((a + b) // 2)) & 255
            elif ft == 4:
                q = a + b - c; pa, pb, pc = abs(q - a), abs(q - b), abs(q - c)
                row[x] = (row[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
            elif ft != 0: raise ValueError(f"unsupported PNG filter {ft}")
        out[y * stride:(y + 1) * stride] = row; prev = row
    return width, height, bytes(out)


class KazakhstanWorldCover(Source):
    info = SourceInfo(
        id="kz_worldcover", title="ESA WorldCover 2021 v200", publisher="ESA WorldCover consortium via Terrascope",
        homepage="https://esa-worldcover.org/en/data-access", license="Creative Commons Attribution 4.0 International (CC BY 4.0)",
        description="Глобальный покров земли 2021 года. Публичный WMS уменьшает карту Казахстана примерно до 1 км на пиксель, цвета декодируются строго по официальной легенде.",
        used_for=["Покров земли", "Доли леса, пашни, травы, кустарника, водно-болотных земель и застройки"],
    )

    def fetch(self, force=False): self.download(URL, FILE, force=force)

    def process(self):
        w, h, rgb = decode_rgb_png((self.raw_dir / FILE).read_bytes())
        rows, unknown = [], set()
        for y in range(h):
            row = []
            for x in range(w):
                c = tuple(rgb[(y * w + x) * 3:(y * w + x) * 3 + 3]); code = RGB_CLASS.get(c, 0)
                if not code and c != (0, 0, 0): unknown.add(c)
                row.append(code)
            rows.append(row)
        if unknown: raise ValueError(f"unknown WorldCover WMS colours: {sorted(unknown)[:10]}")
        return {"vintage": "ESA WorldCover 2021 v200", "_files": [FILE], "bbox": list(BBOX),
                "width": w, "height": h, "rows": rows, "classes": sorted(set(RGB_CLASS.values()))}
