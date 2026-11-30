#!/usr/bin/env python3
"""Extract the 2021 census regional religion and ethnicity tables once.

This is deliberately not a pipeline dependency. Run it with:

    uv run --with pdfplumber python scripts/extract_census_pdf.py

The PDF stores landscape tables as rotated text on portrait pages.  pdfplumber
therefore sees one source table row at one x coordinate and its columns along
the y axis.  The fixed bands below are tied to the published table headers and
guarded by exact regional totals and a 0.5 percent reconciliation threshold.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

import pdfplumber


ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data/raw/kz_census2021_religion/census2021_brief_results_ru.pdf"
OUTPUT_DIR = ROOT / "pipeline/data"
RELIGION_CSV = OUTPUT_DIR / "kz_census2021_religion.csv"
ETHNICITY_CSV = OUTPUT_DIR / "kz_census2021_ethnicity.csv"
FIELDS = ("kato", "region", "group", "persons", "share", "pdf_page")

# The source predates the 2022 regional reform. Compound ids preserve the
# published geography instead of assigning an old aggregate to one successor.
REGIONS = {
    "Қазақстан Республикасы": ("00", "Республика Казахстан"),
    "Ақмола": ("11", "Акмолинская область"),
    "Ақтөбе": ("15", "Актюбинская область"),
    "Алматы": ("19+33", "Алматинская область и область Жетісу"),
    "Атырау": ("23", "Атырауская область"),
    "Батыс Қазақстан": ("27", "Западно-Казахстанская область"),
    "Жамбыл": ("31", "Жамбылская область"),
    "Қарағанды": ("35+62", "Карагандинская область и область Ұлытау"),
    "Қостанай": ("39", "Костанайская область"),
    "Қызылорда": ("43", "Кызылординская область"),
    "Маңғыстау": ("47", "Мангистауская область"),
    "Павлодар": ("55", "Павлодарская область"),
    "Солтүстік Қазақстан": ("59", "Северо-Казахстанская область"),
    "Түркістан": ("61", "Туркестанская область"),
    "Шығыс Қазақстан": ("63+10", "Восточно-Казахстанская и Абайская области"),
    "Нұр-Сұлтан қаласы": ("71", "город Астана"),
    "Алматы қаласы": ("75", "город Алматы"),
    "Шымкент қаласы": ("79", "город Шымкент"),
}

# y bands are half-way between the printed columns. Values within a band are
# joined top to bottom in the rotated source, e.g. 19 + 186 + 015.
ETHNICITY_PAGE_12 = {
    "total": (610, 665),
    "kazakh": (550, 605),
    "russian": (490, 545),
    "uzbek": (425, 485),
    "ukrainian": (365, 424),
    "uyghur": (305, 362),
    "german": (245, 302),
    "tatar": (185, 240),
    "azerbaijani": (125, 191),
    "korean": (65, 119),
}
ETHNICITY_PAGE_14 = {
    "turk": (610, 665),
    "dungan": (550, 605),
    "belarusian": (490, 545),
    "tajik": (425, 485),
    "kurd": (365, 424),
    "polish": (305, 362),
    "kyrgyz": (245, 302),
    "chechen": (185, 240),
    "other_or_unspecified": (65, 160),
}
RELIGION_PAGE_35 = {
    "total": (610, 665),
    "islam": (550, 606),
    "christian": (500, 548),
    "judaism": (280, 320),
    "buddhism": (225, 267),
    "other": (170, 212),
    "refused": (120, 165),
    "nonbeliever": (65, 105),
}


def _words(page):
    return page.extract_words(line_dir="btt", char_dir="ltr", use_text_flow=False)


def _row_name(words: list[dict]) -> str:
    return " ".join(word["text"] for word in sorted(words, key=lambda row: row["top"], reverse=True)
                    if word["top"] >= 675)


def _number(words: list[dict], band: tuple[float, float]) -> int:
    lo, hi = band
    tokens = [word["text"] for word in sorted(words, key=lambda row: row["top"], reverse=True)
              if lo <= word["top"] <= hi and word["text"].isdigit()]
    if not tokens:
        return 0
    return int("".join(tokens))


def _source_rows(page, bands: dict[str, tuple[float, float]], x_min: float, x_max: float) -> dict[str, dict]:
    page_words = _words(page)
    by_x = defaultdict(list)
    for word in page_words:
        if x_min <= word["x0"] <= x_max:
            by_x[round(word["x0"], 1)].append(word)
    rows = {}
    for x, words in by_x.items():
        name = _row_name(words)
        if name not in REGIONS:
            continue
        # Labels and numbers use different fonts and their x origins differ by
        # about 0.3 pt. Collect the complete visual row around the label axis.
        row_words = [word for word in page_words if abs(word["x0"] - x) <= 0.8]
        rows[name] = {key: _number(row_words, band) for key, band in bands.items()}
    return rows


def _assert_reconciled(label: str, rows: dict[str, dict], groups: list[str]) -> None:
    expected = set(REGIONS)
    if set(rows) != expected:
        raise ValueError(f"{label}: expected {len(expected)} geographies, got {len(rows)}; "
                         f"missing={sorted(expected - set(rows))}, extra={sorted(set(rows) - expected)}")
    for name, row in rows.items():
        total = row["total"]
        subtotal = sum(row[group] for group in groups)
        difference = abs(subtotal - total) / total if total else 1
        if difference > 0.005:
            raise ValueError(f"{label}: {name}: groups sum to {subtotal:,}, total is {total:,}, "
                             f"difference {difference:.3%} exceeds 0.5%")
    national = rows["Қазақстан Республикасы"]
    regional_total = sum(row["total"] for name, row in rows.items() if name != "Қазақстан Республикасы")
    difference = abs(regional_total - national["total"]) / national["total"]
    if difference > 0.005:
        raise ValueError(f"{label}: regional totals differ from country by {difference:.3%}")


def _write(path: Path, rows: dict[str, dict], groups: list[str], pages: int | dict[str, int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        for source_name, (kato, region) in REGIONS.items():
            if kato == "00":
                continue
            total = rows[source_name]["total"]
            for group in groups:
                persons = rows[source_name][group]
                pdf_page = pages[group] if isinstance(pages, dict) else pages
                writer.writerow({
                    "kato": kato,
                    "region": region,
                    "group": group,
                    "persons": persons,
                    "share": f"{persons / total:.8f}",
                    "pdf_page": pdf_page,
                })


def main() -> None:
    if not PDF.exists():
        raise SystemExit(f"missing official PDF: {PDF}")
    with pdfplumber.open(PDF) as pdf:
        ethnicity = _source_rows(pdf.pages[12], ETHNICITY_PAGE_12, 175, 385)
        continuation = _source_rows(pdf.pages[14], ETHNICITY_PAGE_14, 130, 340)
        for region, values in continuation.items():
            ethnicity.setdefault(region, {}).update(values)
        religion = _source_rows(pdf.pages[35], RELIGION_PAGE_35, 295, 505)

    ethnic_groups = [key for key in (*ETHNICITY_PAGE_12, *ETHNICITY_PAGE_14) if key != "total"]
    religion_groups = [key for key in RELIGION_PAGE_35 if key != "total"]
    _assert_reconciled("ethnicity", ethnicity, ethnic_groups)
    _assert_reconciled("religion", religion, religion_groups)
    ethnicity_pages = {
        group: 12 if group in ETHNICITY_PAGE_12 else 14
        for group in ethnic_groups
    }
    _write(ETHNICITY_CSV, ethnicity, ethnic_groups, ethnicity_pages)
    _write(RELIGION_CSV, religion, religion_groups, 35)
    print(f"wrote {RELIGION_CSV.relative_to(ROOT)}: {sum(1 for _ in RELIGION_CSV.open()) - 1} rows")
    print(f"wrote {ETHNICITY_CSV.relative_to(ROOT)}: {sum(1 for _ in ETHNICITY_CSV.open()) - 1} rows")


if __name__ == "__main__":
    main()
