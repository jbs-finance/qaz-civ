"""Public support-map application provenance.

Regional coverage itself is published through MacroRadar.  This source anchors
the originating public map in the Almanac without scraping private systems.
"""
from __future__ import annotations

from ..core.source import Source, SourceInfo


class KazakhstanSupportMap(Source):
    info = SourceInfo(
        id="kz_support_map", title="Карта мер поддержки бизнеса Казахстана", publisher="JB Solutions",
        homepage="https://jbs.finance/support-map/", license="Собственные данные JBS Finance, повторное использование в проектах JBS разрешено владельцем; первоисточники мер указаны на карте поддержки",
        description="Публичная карта мер поддержки. Региональный охват передаётся в публичный MacroRadar как kz.support.region_coverage.*.",
        used_for=["Охват мер поддержки по регионам"],
    )
    def fetch(self, force=False): self.download("https://jbs.finance/support-map/app.js", "app.js", force=force)
    def process(self): return {"vintage": "Карта поддержки, публичная версия", "_files": ["app.js"]}
