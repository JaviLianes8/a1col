# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-12-10

First stable release. The 26 names from 0.2.0, their parameter names and defaults,
the frozen reference records and the existing console command remain supported.

### Added

- Run the same command with `python -m a1col`. Both entry points support `--version`.
- Runnable API examples, spreadsheet reference evidence, seeded properties and
  installed upgrade coverage from the published 0.2.0 release.

### Changed

- The Google Sheets preset allows a 20 million row axis for a one-column sheet.
  It does not check the total workbook cell budget or promise those row and
  column limits can be used together. For the former conservative row cap, pass
  `SheetLimits("Legacy Sheets", 18_278, 10_000_000)`.
- Coordinates must fit in 300 decimal digits, even when no spreadsheet grid was
  selected. This covers both notations and keeps representation independent of
  Python's configurable integer-to-text limit. Extremely large experimental
  inputs that 0.2.0 might have accepted now raise `OutOfBoundsError`.
- User-supplied reference text, sheet names, numbers and malformed option values
  are no longer echoed in errors. Use the exception type or status, not its text.
- An invalid anchor, grid argument, flag or move amount raises `TypeError`, rather
  than leaking an attribute or arithmetic error. An integer conversion hook
  that rejects input does not expose its original exception message. Integer-like move values are
  converted before arithmetic.

### Fixed

- A CLI reader closing stdout early no longer emits a traceback for help,
  version output or data. Tab-separated rows stream cell by cell. Diagnostics
  use stderr and keep their error status.

## [0.2.0]

### Added

- `CellRef`: frozen cell reference with absolute markers, sheet, zero-based views,
  `offset`, `translate` and R1C1 conversion.
- `RangeRef`: cell ranges with bounds, size, row-major iteration, containment,
  `overlaps`, `intersection`, `bounding_box`, `offset` and `translate`.
- `ColumnSpan` and `RowSpan` for whole columns (`A:C`) and rows (`1:3`), with
  `offset`, `translate`, `to_range` and R1C1 conversion.
- `parse_ref`, returning the right reference type for any A1 text.
- Sheet quoting helpers: `quote_sheet_name`, `needs_quotes`, `split_sheet`.
- R1C1 conversion relative to an anchor for cells, ranges, whole rows and whole
  columns: `a1_to_r1c1`, `r1c1_to_a1`, `CellRef.from_r1c1`, `RangeRef.from_r1c1`.
- `SheetLimits` with `EXCEL`, `EXCEL_97`, `LIBREOFFICE` and `GOOGLE_SHEETS`, accepted
  as `limits=` by every parser, mover and converter.
- Zero-based helpers `column_to_index0`, `index0_to_column` and the `is_column`
  predicate.
- Typed errors: `A1Error`, `InvalidReferenceError`, `InvalidColumnError`,
  `InvalidRowError`, `OutOfBoundsError`, all `ValueError` subclasses.
- The `a1col` command line tool: `column`, `parse`, `cells`, `r1c1`, `a1`, `offset`.
- `GUIDE.md`.

### Changed

- `column_to_index` and `index_to_column` accept an optional `limits=` and raise the
  typed errors above (still `ValueError`), or `TypeError` for a wrong argument type.
  Indexes of any integer type (NumPy integers included) keep working.

## [0.1.0]

- Add `column_to_index` and `index_to_column` for A1 column letters and one-based indices.
