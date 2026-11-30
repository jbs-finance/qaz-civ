"""Tiny dependency-free reader for the cell values of an XLSX workbook."""

from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


def _parse(data: bytes) -> ET.Element:
    """Parse one XLSX part; a DTD is never legitimate there and is the entity-expansion vector."""
    if b"<!DOCTYPE" in data[:4096].upper() or b"<!ENTITY" in data.upper():
        raise ValueError("XLSX part with a DTD or entity declaration is rejected")
    return ET.fromstring(data)


MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
_COL = re.compile(r"[A-Z]+")


def column_index(reference: str) -> int:
    """Return the zero-based column number from an Excel reference such as AB12."""
    letters = _COL.match(reference.upper()).group()
    value = 0
    for letter in letters:
        value = value * 26 + ord(letter) - ord("A") + 1
    return value - 1


def workbook_rows(path: str | Path) -> dict[str, list[dict[int, str]]]:
    """Read cached values as sparse ``{column: value}`` rows keyed by sheet name.

    Formula cells use the value cached by the publisher. This is intentional:
    the pipeline does not evaluate spreadsheets or execute embedded content.
    """
    with zipfile.ZipFile(path) as book:
        names = set(book.namelist())
        shared = []
        if "xl/sharedStrings.xml" in names:
            root = _parse(book.read("xl/sharedStrings.xml"))
            shared = ["".join(node.text or "" for node in item.iter(MAIN + "t"))
                      for item in root.findall(MAIN + "si")]
        workbook = _parse(book.read("xl/workbook.xml"))
        relationships = _parse(book.read("xl/_rels/workbook.xml.rels"))
        targets = {node.attrib["Id"]: node.attrib["Target"] for node in relationships}
        result = {}
        for sheet in workbook.find(MAIN + "sheets"):
            target = targets[sheet.attrib[REL]].lstrip("/")
            if not target.startswith("xl/"):
                target = "xl/" + target
            root = _parse(book.read(target))
            rows = []
            for row in root.iter(MAIN + "row"):
                values = {}
                for cell in row.findall(MAIN + "c"):
                    value_node = cell.find(MAIN + "v")
                    value = "" if value_node is None else value_node.text or ""
                    kind = cell.attrib.get("t")
                    if kind == "s" and value:
                        value = shared[int(value)]
                    elif kind == "inlineStr":
                        value = "".join(node.text or "" for node in cell.iter(MAIN + "t"))
                    values[column_index(cell.attrib["r"])] = value
                rows.append(values)
            result[sheet.attrib["name"]] = rows
        return result


def sheet_names(path: str | Path) -> list[str]:
    """Return workbook sheet names without reading their cell data."""
    with zipfile.ZipFile(path) as book:
        root = _parse(book.read("xl/workbook.xml"))
    return [sheet.attrib["name"] for sheet in root.findall(MAIN + "sheets/" + MAIN + "sheet")]
