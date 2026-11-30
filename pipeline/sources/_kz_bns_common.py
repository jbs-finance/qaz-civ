"""Shared, deterministic helpers for official BNS regional workbooks."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from ..core.kz_regions import BY_KATO


LICENSE = ("Официальная статистика БНС АСПиР РК: свободное, бесплатное и бессрочное "
           "использование в любых целях со ссылкой на источник "
           "(условия: https://stat.gov.kz/ru/description/)")


def norm(value) -> str:
    return " ".join(str("" if value is None else value).casefold().replace("ё", "е").replace("–", "-").split())


REGIONS = {
    "abay": "10", "akmola": "11", "аktobе": "15", "aktobe": "15", "аlmaty": "19", "almaty": "19",
    "аtyrau": "23", "аtyrau oblysy": "23", "atyrau": "23", "batys kazakhstan": "27",
    "batys-kazakhstan": "27", "zhambyl": "31", "zhetisu": "33", "karagandy": "35", "кaragandy": "35",
    "kostanay": "39", "коstanay": "39", "kyzylorda": "43", "кyzylorda": "43", "mangystau": "47",
    "мangystau": "47", "pavlodar": "55", "soltustik kazakhstan": "59", "soltustik кazakhstan": "59",
    "turkistan": "61", "ulytau": "62", "shygys kazakhstan": "63", "astana city": "71",
    "almaty city": "75", "shymkent city": "79",
}


def region_code(value) -> str | None:
    return REGIONS.get(norm(value).strip())


def number(value, *, integer=False):
    text = str("" if value is None else value).strip().replace(" ", "").replace(",", ".")
    if not text or text.casefold() in {"-", "x", "..."}:
        return None
    try:
        parsed = Decimal(text)
    except InvalidOperation:
        return None
    return int(parsed) if integer else float(parsed)


def require_regions(rows: dict, label: str) -> dict:
    if set(rows) != set(BY_KATO):
        missing = sorted(set(BY_KATO) - set(rows))
        extra = sorted(set(rows) - set(BY_KATO))
        raise ValueError(f"{label}: expected 20 regions, got {len(rows)}; missing={missing}, extra={extra}")
    return rows
