"""Grid size limits of common spreadsheet applications."""

from __future__ import annotations

import operator
from dataclasses import dataclass

from ._errors import A1Error, OutOfBoundsError
from ._validation import check_capacity, int_value, text_value


@dataclass(frozen=True)
class SheetLimits:
    """The largest one-based column and row an application accepts.

    ``max_columns`` and ``max_rows`` are inclusive. Pass an instance as ``limits=`` to
    any parser or mover to reject references that fall outside that grid.

    >>> from a1col import SheetLimits
    >>> SheetLimits("Small", 2, 4).last_column
    'B'
    """

    name: str
    max_columns: int
    max_rows: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "name", text_value(self.name, "grid name"))
        for field in ("max_columns", "max_rows"):
            value = getattr(self, field)
            try:
                number = None if isinstance(value, bool) else operator.index(value)
            except TypeError:
                number = None
            if number is None or number < 1:
                raise A1Error(f"{field} must be a positive integer")
            object.__setattr__(self, field, check_capacity(number, field))

    @property
    def last_column(self) -> str:
        """The letters of the last column, for example ``"XFD"`` for Excel."""
        from ._columns import index_to_column

        return index_to_column(self.max_columns)

    def check_column(self, column: int) -> int:
        """Return ``column`` unchanged, or raise ``OutOfBoundsError`` if it is off the grid."""
        value = int_value(column, "column", allow_bool=True)
        if not 1 <= value <= self.max_columns:
            raise OutOfBoundsError("column is outside the configured grid")
        return column

    def check_row(self, row: int) -> int:
        """Return ``row`` unchanged, or raise ``OutOfBoundsError`` if it is off the grid."""
        value = int_value(row, "row", allow_bool=True)
        if not 1 <= value <= self.max_rows:
            raise OutOfBoundsError("row is outside the configured grid")
        return row

    def contains(self, column: int, row: int) -> bool:
        """Return whether the one-based ``column`` and ``row`` both lie on this grid."""
        col = int_value(column, "column", allow_bool=True)
        line = int_value(row, "row", allow_bool=True)
        return 1 <= col <= self.max_columns and 1 <= line <= self.max_rows


def validated_grid(limits: SheetLimits) -> SheetLimits:
    if not issubclass(type(limits), SheetLimits):
        raise TypeError("limits must be a SheetLimits instance")
    return limits


def check_limits(limits: SheetLimits | None, label: str, value: int) -> int:
    if limits is None:
        return value
    grid = validated_grid(limits)
    check = grid.check_column if label == "column" else grid.check_row
    return check(value)


EXCEL = SheetLimits("Excel", 16_384, 1_048_576)
"""Excel 2007 and later: 16,384 columns (``A`` to ``XFD``) by 1,048,576 rows.

>>> from a1col import EXCEL
>>> EXCEL.last_column
'XFD'
"""

EXCEL_97 = SheetLimits("Excel 97-2003", 256, 65_536)
"""The legacy ``.xls`` grid: 256 columns (``A`` to ``IV``) by 65,536 rows.

>>> from a1col import EXCEL_97
>>> EXCEL_97.max_rows
65536
"""

LIBREOFFICE = SheetLimits("LibreOffice Calc", 16_384, 1_048_576)
"""Standard LibreOffice Calc 7.4 and later grid: 16,384 by 1,048,576.

>>> from a1col import LIBREOFFICE
>>> LIBREOFFICE.max_columns
16384
"""

GOOGLE_SHEETS = SheetLimits("Google Sheets", 18_278, 20_000_000)
"""Google Sheets: 18,278 columns (``A`` to ``ZZZ``).

The row ceiling uses the 20 million cell cap across the spreadsheet. Axes
are checked independently; the preset does not validate total workbook capacity.

>>> from a1col import GOOGLE_SHEETS
>>> GOOGLE_SHEETS.max_rows
20000000
"""
