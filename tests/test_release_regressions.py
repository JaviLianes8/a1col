from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest

import a1col
from a1col import (
    GOOGLE_SHEETS,
    CellRef,
    ColumnSpan,
    InvalidColumnError,
    InvalidReferenceError,
    OutOfBoundsError,
    RangeRef,
    RowSpan,
    SheetLimits,
    a1_to_r1c1,
    column_to_index,
    index_to_column,
    r1c1_to_a1,
    split_sheet,
)

_MARKER = "private-workbook-entry"
_AXIS_MAX = 10**300 - 1


def test_google_preset_uses_current_row_ceiling() -> None:
    assert GOOGLE_SHEETS.max_rows == 20_000_000
    assert CellRef.parse("A20000000", limits=GOOGLE_SHEETS) == CellRef(1, 20_000_000)
    with pytest.raises(OutOfBoundsError):
        CellRef.parse("A20000001", limits=GOOGLE_SHEETS)


@pytest.mark.parametrize(
    ("run", "text", "error"),
    [
        (column_to_index, "private-workbook-entry!1", InvalidColumnError),
        (CellRef.parse, "private-workbook-entry!A1", InvalidReferenceError),
        (RangeRef.parse, "'private-workbook-entry'!A1:B2:C3", InvalidReferenceError),
        (ColumnSpan.parse, "'private-workbook-entry'!AA:9", InvalidReferenceError),
        (RowSpan.parse, "'private-workbook-entry'!0:3", InvalidReferenceError),
        (r1c1_to_a1, "'private-workbook-entry'!R[1]C1", InvalidReferenceError),
        (split_sheet, "'private-workbook-entry" + "x" * 10000, InvalidReferenceError),
    ],
)
def test_user_text_is_not_in_diagnostics(
    run: Callable[[str], object], text: str, error: type[Exception]
) -> None:
    with pytest.raises(error) as raised:
        run(text)
    assert _MARKER not in str(raised.value)
    assert len(str(raised.value)) < 100
    assert raised.value.__cause__ is None


def test_invalid_public_argument_types_do_not_leak_implementation_exceptions() -> None:
    with pytest.raises(TypeError, match="limits must be"):
        CellRef.parse("A1", limits=cast(SheetLimits, object()))
    with pytest.raises(TypeError, match="anchor must be"):
        a1_to_r1c1("A1", cast(CellRef, object()))
    with pytest.raises(TypeError, match="anchor must be"):
        CellRef.from_r1c1("RC", cast(CellRef, object()))
    with pytest.raises(TypeError, match="rows must be"):
        CellRef(1, 2).translate(rows=cast(int, True))
    with pytest.raises(TypeError, match="row_absolute must be"):
        CellRef(1, 1, row_absolute=cast(bool, 1))
    with pytest.raises(TypeError, match="range corners must be"):
        RangeRef(CellRef(1, 1), cast(CellRef, object()))


@pytest.mark.parametrize(
    "run",
    [
        lambda: CellRef.parse("A" + "8" * 4301),
        lambda: r1c1_to_a1("R" + "8" * 4301 + "C1"),
        lambda: r1c1_to_a1("R[" + "8" * 4301 + "]C1", "A1"),
        lambda: column_to_index("Z" * 4301),
        lambda: index_to_column(_AXIS_MAX + 1),
        lambda: SheetLimits("Huge", _AXIS_MAX + 1, 1),
    ],
)
def test_oversized_axes_raise_domain_error(run: Callable[[], object]) -> None:
    with pytest.raises(OutOfBoundsError) as raised:
        run()
    assert len(str(raised.value)) < 100


def test_axis_ceiling_round_trips_between_notations() -> None:
    col = index_to_column(_AXIS_MAX)
    assert column_to_index(col) == _AXIS_MAX
    a1 = f"${col}${_AXIS_MAX}"
    r1c1 = f"R{_AXIS_MAX}C{_AXIS_MAX}"
    assert a1_to_r1c1(a1) == r1c1
    assert r1c1_to_a1(r1c1) == a1


def test_highest_rectangle_fits_a_low_interpreter_digit_threshold() -> None:
    source = str(Path(a1col.__file__).resolve().parent.parent)
    code = (
        "import sys; sys.path.insert(0,sys.argv[1]); "
        "(sys.set_int_max_str_digits(640) if hasattr(sys, 'set_int_max_str_digits') else None); "
        "from a1col import RangeRef, CellRef; m=10**300-1; "
        "r=RangeRef(CellRef(1,1),CellRef(m,m)); "
        "assert len(str(r.size)) == 600; assert RangeRef.parse(str(r)) == r"
    )
    subprocess.run([sys.executable, "-S", "-c", code, source], check=True, timeout=30)
