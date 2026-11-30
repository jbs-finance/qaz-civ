"""Status record for the 2021 Kazakhstan census.

The Bureau of National Statistics publication is the intended primary source,
but this project has not accepted a stable machine-readable download and a
reusable licence for the detailed tables yet.  This source deliberately emits
an empty payload: it documents the gap without turning unknown values into
zeros or scraping the publication.
"""
from __future__ import annotations

from ..core.source import Source, SourceInfo


class KazakhstanCensus2021(Source):
    info = SourceInfo(
        id="kz_census2021", title="БНС: Национальная перепись населения 2021",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/ru/census/2021/",
        license="Не подтверждена для автоматической выгрузки: данные не используются",
        description="Первичный кандидат для возраста, образования и занятости. В этой сборке нет подтверждённой машиночитаемой выгрузки, поэтому показатели остаются null.",
        used_for=["City View: возраст и образование, когда будет принята выгрузка"],
    )

    def fetch(self, force=False):
        # No request: a web page is not a stable data API and its licence has
        # not been accepted.  This is intentional, not an unavailable cache.
        return None

    def process(self):
        return {"vintage": "Нет принятой машиночитаемой выгрузки", "_files": [], "rows": [], "available": False}
