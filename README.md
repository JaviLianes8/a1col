# a1col

[![Lianes8 Certified](https://lianes8studio.com/certified/lianes8-certified-badge.svg)](https://lianes8studio.com/certified)

Spreadsheet A1 references for Python: column letters, cells, ranges, whole rows and
columns, sheet names with correct quoting, and R1C1 conversion. Typed, frozen,
dependency free.

[![PyPI version](https://img.shields.io/pypi/v/a1col)](https://pypi.org/project/a1col/)

## Install

```
pip install a1col
```

## Usage

```pycon
>>> from a1col import column_to_index, index_to_column
>>> [column_to_index(s) for s in ("A", "AA", "aa", "$C")]
[1, 27, 27, 3]
>>> index_to_column(28), index_to_column(27)
('AB', 'AA')
```

Zero-based variants carry the base in their name:

```pycon
>>> from a1col import column_to_index0, index0_to_column
>>> column_to_index0("A"), index0_to_column(26)
(0, 'AA')
```

### Cells, ranges and sheets

```pycon
>>> from a1col import CellRef, RangeRef, parse_ref
>>> cell = CellRef.parse("'Q1 Sales'!$B3")
>>> cell.column, cell.row, cell.sheet
(2, 3, 'Q1 Sales')
>>> print(cell.offset(rows=1, columns=1))
'Q1 Sales'!$C4
>>> print(cell.translate(rows=1, columns=1))
'Q1 Sales'!$B4
>>> rng = RangeRef.parse("A1:C3")
>>> rng.width, rng.height, rng.size, CellRef.parse("B2") in rng
(3, 3, 9, True)
>>> str(rng.intersection(RangeRef.parse("B2:D4")))
'B2:C3'
>>> [str(c) for c in RangeRef.parse("A1:B2")]
['A1', 'B1', 'A2', 'B2']
>>> type(parse_ref("A:C")).__name__, type(parse_ref("1:3")).__name__
('ColumnSpan', 'RowSpan')
```

### R1C1 and application limits

```pycon
>>> from a1col import EXCEL, EXCEL_97, CellRef, OutOfBoundsError, a1_to_r1c1, r1c1_to_a1
>>> a1_to_r1c1("B3", "A1"), r1c1_to_a1("R[-1]C[2]", "C3")
('R[2]C[1]', 'E2')
>>> r1c1_to_a1("R5C3"), a1_to_r1c1("A:C")
('$C$5', 'C1:C3')
>>> str(CellRef.parse("XFD1048576", limits=EXCEL))
'XFD1048576'
>>> try:
...     CellRef.parse("IW1", limits=EXCEL_97)
... except OutOfBoundsError as exc:
...     print(type(exc).__name__)
OutOfBoundsError
```

Presets: `EXCEL` (16,384 columns to `XFD`, 1,048,576 rows), `EXCEL_97` (256 by
65,536), `LIBREOFFICE` (Calc 7.4 and later, same grid as Excel) and `GOOGLE_SHEETS`
(retains the 18,278-column preset value, `ZZZ`). The Google preset checks each axis, not the whole workbook's
20 million cell budget. Without `limits`, only the common 300-digit coordinate bound applies.

### Errors

Reference errors are `ValueError` subclasses of `A1Error`: `InvalidReferenceError` (with
`InvalidColumnError` and `InvalidRowError` below it) for bad text, and
`OutOfBoundsError` for numbers below one or past the chosen limits. A wrong argument
type (for example a float where an index is expected) raises `TypeError`.

## Command line

```
$ a1col column AA
27
$ a1col parse "'My Sheet'!A1:C3"
kind: range
a1: 'My Sheet'!A1:C3
sheet: My Sheet
columns: 1..3
rows: 1..3
size: 3 rows x 3 columns = 9 cells
$ a1col cells --by-row A1:B2
A1	B1
A2	B2
$ a1col r1c1 B3 --anchor A1
R[2]C[1]
$ a1col offset B2 --rows 3 --columns -1
A5
```

`a1col --help` lists every command with examples. Results go to stdout; errors go
to stderr with exit code 1. `python -m a1col` is equivalent to the installed
command. Use `a1col --version` to check the installed version.

See [the guide](https://github.com/JaviLianes8/a1col/blob/main/GUIDE.md) and [changelog](https://github.com/JaviLianes8/a1col/blob/main/CHANGELOG.md) for every concept and edge case.

## Why

Spreadsheet column letters count in base 26 with no zero, so `Z` is followed by
`AA`, not `BA`. References add absolute markers, sheet names with their own quoting
rules, and a second notation (R1C1) that is relative to the cell holding the
formula. The standard library has no primitive for any of it, and reaching for a
full workbook library just to read `'Q1'!$A$1:C3` pulls in a large dependency. This
package does only that, with no dependencies.

## License

MIT. See [LICENSE](https://github.com/JaviLianes8/a1col/blob/main/LICENSE).

## Links

- Website: https://lianes8studio.com
- GitHub: https://github.com/JaviLianes8
- LinkedIn: https://www.linkedin.com/in/jlianes/
