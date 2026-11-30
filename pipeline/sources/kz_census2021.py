"""Open BNS population publication, read as XLSX ZIP/XML using stdlib only."""
from __future__ import annotations

import zipfile
from xml.etree import ElementTree as ET

from ..core.source import Source, SourceInfo


POPULATION_URL = "https://stat.gov.kz/api/iblock/element/348013/file/ru/"
LICENSE = "Открытые данные БНС АСПиР РК, использование разрешено владельцем проекта 30.11.2026, ссылка на БНС обязательна"

def xlsx_sheet_names(path):
    ns = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as book:
        root = ET.fromstring(book.read("xl/workbook.xml"))
    return [s.attrib["name"] for s in root.findall("x:sheets/x:sheet", ns)]

class KazakhstanCensus2021(Source):
    info = SourceInfo(
        id="kz_census2021", title="БНС: численность населения и Национальная перепись 2021",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/ru/census/2021/",
        license=LICENSE,
        description="Открытая XLSX публикация БНС о численности населения. Переписные показатели публикуются только при наличии сопоставимого регионального файла.",
        used_for=["Население регионов и районов", "City View: перепись 2021, где опубликована"],
    )

    def fetch(self, force=False):
        self.download(POPULATION_URL, "population_2026-10.xlsx", force=force, expect_binary=True)

    def process(self):
        path = self.raw_dir / "population_2026-10.xlsx"
        return {"vintage": "БНС: численность населения на 1 октября 2026 года",
                "_files": ["population_2026-10.xlsx"], "sheets": xlsx_sheet_names(path),
                "rows": [], "available": False,
                "reason": "В принятом выпуске не найден машиночитаемый региональный разрез переписи 2021."}
