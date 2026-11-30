"""ETOPO1 elevation and Caspian bathymetry over Kazakhstan."""

import csv

from ..core.source import Source, SourceInfo

STRIDE = 5
LAT, LON = (38, 58), (44, 90)
URL = (
    "https://coastwatch.pfeg.noaa.gov/erddap/griddap/etopo180.csv"
    f"?altitude%5B({LAT[0]}):{STRIDE}:({LAT[1]})%5D%5B({LON[0]}):{STRIDE}:({LON[1]})%5D"
)
FILE = f"etopo_kz_stride{STRIDE}.csv"


class KazakhstanEtopo(Source):
    info = SourceInfo(
        id="kz_etopo", title="ETOPO1 global relief model", publisher="NOAA NCEI via ERDDAP",
        homepage="https://www.ncei.noaa.gov/products/etopo-global-relief-model",
        license="Public domain (U.S. Government work)",
        description="Высоты суши и глубины Каспийского моря с шагом около 9 км.",
        used_for=["Рельеф", "Высота", "Глубина Каспия"],
    )

    def fetch(self, force=False):
        self.download(URL, FILE, force=force)

    def process(self):
        lat, lon, alt = [], [], []
        with open(self.raw_dir / FILE, newline="") as f:
            rows = csv.reader(f)
            next(rows), next(rows)
            for la, lo, al in rows:
                if al == "NaN":
                    continue
                lat.append(round(float(la), 4)); lon.append(round(float(lo), 4)); alt.append(round(float(al)))
        return {"vintage": "ETOPO1, sampled every ~9 km", "_files": [FILE], "lat": lat, "lon": lon, "alt": alt}
