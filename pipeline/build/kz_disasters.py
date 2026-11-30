"""Explicit unavailable Kazakhstan natural hazard variant."""

from __future__ import annotations

import json
from pathlib import Path

from ..core.store import load_interim_payload, write_web

REQUIRES = ["_kz_scaffold", "kz_emergency"]
PRODUCES = ["disasters.json"]


def unavailable_document(source: dict, vintage: str | None) -> dict:
    """Return the common explicit-absence shape used by optional KZ layers."""
    if source.get("country") != "kz":
        raise ValueError("kz_emergency: country must be 'kz'")
    if source.get("available") is not False:
        raise ValueError("kz_emergency: unavailable source expected")
    if source.get("scope") != "district":
        raise ValueError("kz_emergency: scope must be 'district'")
    reason = source.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("kz_emergency: unavailable source needs a reason")
    if not isinstance(vintage, str) or not vintage.strip():
        raise ValueError("kz_emergency: source vintage is missing")
    return {
        "version": 1,
        "country": "kz",
        "vintage": vintage,
        "sources": ["kz_emergency"],
        "available": False,
        "scope": "district",
        "reason": reason,
        "rule": None,
        "regions": {},
        "types": [],
    }


def build() -> None:
    payload = load_interim_payload("kz_emergency")
    write_web("disasters.json", unavailable_document(payload["data"], payload.get("vintage")))


def check(web_dir: Path) -> list[tuple[str, str]]:
    path = Path(web_dir) / "disasters.json"
    if not path.exists():
        return [("NOTE", "disasters.json: не построен")]
    try:
        doc = json.loads(path.read_text())
    except ValueError as exc:
        return [("FAIL", f"disasters.json: неверный JSON ({exc})")]
    if not isinstance(doc, dict):
        return [("FAIL", "disasters.json: верхний уровень должен быть объектом")]
    # The US builder owns the full FEMA/NOAA variant.  This country adapter
    # must not reinterpret or reject it when checks run for --country us.
    if doc.get("country") != "kz":
        return [("NOTE", "disasters.json: не казахстанский файл")]

    required = ("version", "country", "vintage", "sources", "available", "scope",
                "reason", "rule", "regions", "types")
    missing = [key for key in required if key not in doc]
    if missing:
        return [("FAIL", f"disasters.json: отсутствуют ключи {missing}")]
    errors = []
    if doc["version"] != 1:
        errors.append("version должен быть 1")
    if not isinstance(doc["vintage"], str) or not doc["vintage"].strip():
        errors.append("vintage должен быть непустой строкой")
    if doc["sources"] != ["kz_emergency"]:
        errors.append("sources должен ссылаться только на kz_emergency")
    if doc["available"] is not False or doc["scope"] != "district":
        errors.append("требуется available false со scope district")
    if not isinstance(doc["reason"], str) or not doc["reason"].strip():
        errors.append("причина недоступности обязательна")
    if doc["rule"] is not None or doc["regions"] != {} or doc["types"] != []:
        errors.append("rule, regions и types должны оставаться пустыми без набора событий")
    if errors:
        return [("FAIL", f"disasters.json: {'; '.join(errors)}")]
    return [("NOTE", f"disasters.json: недоступен на уровне районов: {doc['reason']}")]
