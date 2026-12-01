"""Public support-map application provenance.

This source anchors the public map in the Almanac without scraping private
systems.  No statistical value is imported from it.
"""
from __future__ import annotations

from ..core.source import Source, SourceInfo


class KazakhstanSupportMap(Source):
    info = SourceInfo(
        id="kz_support_map", title="Карта мер поддержки бизнеса Казахстана", publisher="JB Solutions",
        homepage="https://jbs.finance/support-map/", license="Собственные данные JBS Finance, повторное использование в проектах JBS разрешено владельцем; первоисточники мер указаны на карте поддержки",
        description="Публичная карта мер поддержки. Статистические значения из нее не переносятся в показатели карты.",
        used_for=["Ссылка на карту мер поддержки"],
    )
    def fetch(self, force=False): self.download("https://jbs.finance/support-map/app.js", "app.js", force=force)
    def process(self): return {"vintage": "Карта поддержки, публичная версия", "_files": ["app.js"]}
