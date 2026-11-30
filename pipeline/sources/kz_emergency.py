"""Metadata probe for the Ministry of Emergency Situations hazard dataset."""

from __future__ import annotations

from ..core.source import Source, SourceInfo


DATASET_URL = "https://data.egov.kz/datasets/view?index=kazakstan_respublikasy_aumagyn5"
PASSPORT = "passport.html"
COUNTRY = "kz"
SCOPE = "district"
VINTAGE = "Паспорт набора обновлён 2025-12-30"
UNAVAILABLE_REASON = (
    "Прямой машиночитаемый файл и лицензия не опубликованы. "
    "API data.egov.kz требует ключ и без него возвращает 403."
)


class KazakhstanEmergency(Source):
    info = SourceInfo(
        id="kz_emergency",
        title="Подверженность территории Казахстана к природным стихийным бедствиям",
        publisher="Министерство по чрезвычайным ситуациям Республики Казахстан",
        homepage=DATASET_URL,
        license="Не подтверждена для прямого файла: паспорт набора доступен публично, ссылка на данные отсутствует, API требует ключ",
        description="Паспорт обновлён 30.12.2025, но публичная страница не показывает строки или прямой файл. Доступ к API требует авторизацию и возвращает 403 без ключа. Проект не обходит это ограничение.",
        used_for=["Явное пустое состояние слоя риска стихийных бедствий"],
    )

    def fetch(self, force=False):
        # Only the public passport is cached.  The data API requires a key and
        # the project policy forbids adding an authenticated workaround.
        self.download(DATASET_URL, PASSPORT, force=force)

    def process(self):
        page = (self.raw_dir / PASSPORT).read_text(encoding="utf-8", errors="replace")
        if "kazakstan_respublikasy_aumagyn5" not in page:
            raise ValueError("data.egov.kz hazard passport returned unexpected content")
        return {
            "vintage": VINTAGE,
            "_files": [PASSPORT],
            "country": COUNTRY,
            "available": False,
            "scope": SCOPE,
            "reason": UNAVAILABLE_REASON,
            "dataset_url": DATASET_URL,
        }
