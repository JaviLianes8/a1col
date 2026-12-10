from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import TypedDict, cast

import pytest

from a1col import EXCEL, EXCEL_97, GOOGLE_SHEETS, LIBREOFFICE, CellRef, a1_to_r1c1, r1c1_to_a1

_ROOT = Path(__file__).parent / "upstream"


class Source(TypedDict):
    file: str
    url: str
    bytes: int
    sha256: str


class ExcelCase(TypedDict):
    anchor: str
    a1: str
    book_r1c1: str
    book_a1: str


class Grid(TypedDict):
    rows: int
    columns: int


class ExcelOutput(TypedDict):
    excel_version: str
    excel_build: str
    captured: str
    grid: Grid
    excel97: Grid
    cases: list[ExcelCase]


def test_fetched_sources_match_the_recorded_manifest() -> None:
    manifest = json.loads((_ROOT / "MANIFEST.json").read_text(encoding="utf-8"))
    rows = cast(list[Source], manifest)
    directory = _ROOT / "data"
    if not directory.exists():
        pytest.skip("optional upstream snapshots were not fetched")
    sources = {}
    for entry in rows:
        data = (directory / entry["file"]).read_bytes()
        assert len(data) == entry["bytes"]
        assert hashlib.sha256(data).hexdigest() == entry["sha256"]
        sources[entry["file"]] = data
    position = re.search(
        rb"<p>([A-Z]+[0-9]+) (?:-|\xe2\x80\x93) a reference to the cell in the bottom right",
        sources["excel-a1.html"],
    )
    assert position
    corner = CellRef.parse(position[1].decode("ascii"), limits=EXCEL)
    assert (corner.column, corner.row) == (EXCEL.max_columns, EXCEL.max_rows)
    grammar = sources["excel-r1c1.html"]
    assert b"R1C1-relative-number" in grammar and b"R1C1-absolute-number" in grammar
    assert a1_to_r1c1("B2", "C3") == "R[-1]C[-1]"
    calc = sources["calc-address.hxx"]
    for token, count in (
        (b"MAXROWCOUNT", LIBREOFFICE.max_rows),
        (b"MAXCOLCOUNT", LIBREOFFICE.max_columns),
    ):
        match = re.search(rb"\b" + token + rb"\s*=\s*([0-9]+);", calc)
        assert match and int(match[1]) == count
    google = re.search(rb"(\d+) million cells per spreadsheet", sources["google-sheets.html"])
    assert google and int(google[1]) * 1_000_000 == GOOGLE_SHEETS.max_rows


def test_captured_excel_conversions_and_grids() -> None:
    source = _ROOT / "excel-output.json"
    if not source.exists():
        pytest.skip("optional Excel capture is absent")
    data = cast(ExcelOutput, json.loads(source.read_text(encoding="utf-8")))
    assert data["excel_build"] and data["captured"]
    assert (data["grid"]["columns"], data["grid"]["rows"]) == (EXCEL.max_columns, EXCEL.max_rows)
    assert (data["excel97"]["columns"], data["excel97"]["rows"]) == (
        EXCEL_97.max_columns,
        EXCEL_97.max_rows,
    )
    assert len(data["cases"]) == 13
    for case in data["cases"]:
        # Excel makes a workbook qualifier explicit for its own sheet. Compare
        # only addresses in this single synthetic workbook, not external links.
        actual_r1c1 = re.sub(r"^'\[[^\]]+\]", "'", case["book_r1c1"])
        actual_a1 = re.sub(r"^'\[[^\]]+\]", "'", case["book_a1"])
        assert a1_to_r1c1(case["a1"], case["anchor"]) == actual_r1c1
        assert r1c1_to_a1(actual_r1c1, case["anchor"]) == actual_a1
