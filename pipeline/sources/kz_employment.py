"""Status record for BNS regional employment by economic activity."""
from __future__ import annotations

from ..core.source import Source, SourceInfo


class KazakhstanEmployment(Source):
    info = SourceInfo(
        id="kz_employment", title="БНС: занятое население по видам экономической деятельности",
        publisher="Бюро национальной статистики Республики Казахстан",
        homepage="https://stat.gov.kz/ru/industries/labor-and-income/stat-empt/",
        license="Не подтверждена для автоматической выгрузки: данные не используются",
        description="Первичный кандидат для коэффициента локализации отраслей. Стабильная выгрузка с лицензией пока не подтверждена, поэтому специализация не рассчитывается.",
        used_for=["Специализация регионов по занятости, когда будет принята выгрузка"],
    )

    def fetch(self, force=False):
        return None

    def process(self):
        return {"vintage": "Нет принятой машиночитаемой выгрузки", "_files": [], "rows": [], "available": False}
