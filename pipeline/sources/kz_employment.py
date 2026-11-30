"""BNS regional GRP public CSV input."""
from __future__ import annotations

import csv
from decimal import Decimal, InvalidOperation

from ..core.source import Source, SourceInfo
from ..core.kz_regions import BY_KATO

GRP_URL = "https://stat.gov.kz/api/iblock/element/5923/csv/file/ru/"
LICENSE = "Открытые данные БНС АСПиР РК, использование разрешено владельцем проекта 30.11.2026, ссылка на БНС обязательна"

def _norm(s): return " ".join((s or "").casefold().replace("ё", "е").split())
def _number(v):
    try: return int(Decimal((v or "").replace(" ", "").replace(",", ".")))
    except InvalidOperation: return None


class KazakhstanEmployment(Source):
    info = SourceInfo(
        id="kz_employment", title="БНС: занятое население по видам экономической деятельности",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/ru/industries/labor-and-income/stat-empt/",
        license=LICENSE,
        description="Открытый CSV БНС: ВРП по регионам. Занятость добавляется только с отдельной опубликованной сопоставимой выгрузкой.",
        used_for=["ВРП регионов: Gold", "Занятость по отраслям и специализация, когда опубликована"],
    )

    def fetch(self, force=False):
        self.download(GRP_URL, "grp.csv", force=force)

    def process(self):
        names = {code: _norm(meta[2]) for code, meta in BY_KATO.items()}
        # BNS writes the three republican cities as «г.X», while the canonical
        # directory deliberately uses their official short names.
        names.update({"71": "г.астана", "75": "г.алматы", "79": "г.шымкент",
                      "10": "область абай", "33": "область жетісу", "62": "область ұлытау"})
        grp = {}
        with (self.raw_dir / "grp.csv").open(encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                period, value = str(row.get("PERIOD") or ""), _number(row.get("VAL"))
                if len(period) != 6 or not period.endswith("12") or value is None: continue
                for code, name in names.items():
                    if _norm(row.get("КАТО(по каталогу)")) == name and (code not in grp or period > grp[code]["period"]):
                        grp[code] = {"period": period, "value": value}
        return {"vintage": "БНС: Валовой региональный продукт, CSV, 12.10.2026", "_files": ["grp.csv"],
                "grp": grp, "employment": [], "available": bool(grp),
                "employment_reason": "Открытый сопоставимый CSV занятости по видам деятельности ещё не выбран."}
