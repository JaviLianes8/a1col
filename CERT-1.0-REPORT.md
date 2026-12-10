# a1col 1.0.0 certification report

Reviewed revision: `100a56c8432cd162f454e5cc3556fd97b71c78fc`. The release archives do not include this report.

## Final scorecard

| Item | Result | Evidence |
| --- | --- | --- |
| 1 | PASS | All 26 exported names, signatures, defaults and class call signatures match the installed 0.2.0 baseline. Deliberate limit changes appear in the changelog. |
| 2 | PASS | The exact export list resolves from `a1col`; public examples import from that package. |
| 3 | PASS | 92 executable examples and 16 command vectors on each of the two installed launchers. |
| 4 | PASS | Source mypy passed on 17 files and the full strict check on 36. The wheel ships `py.typed`. |
| 5 | PASS | Fixed diagnostics omit rejected caller strings. The four index-conversion entry points preserve the original allocation and interruption signals. |
| 6 | PASS | 359 tests cover columns, cells, ranges, spans, markers, presets, R1C1, CLI, regression cases and installed consumers. |
| 7 | PASS | Four pinned official sources and 13 real Excel conversions in both directions. Independent arithmetic and openpyxl comparisons below. |
| 8 | PASS | Fresh external wheel and sdist installs; actual update from PyPI 0.2.0, both CLI and five locally created records across six serialization protocols. |
| 9 | PASS | Seeded round trips, fixed parser diagnostics, digit bounds, linear quote scanning, streaming TSV and actual closed pipes. |
| 10 | PASS | Seven native Windows builds and Ubuntu CPython 3.14.4 under WSL: 359 passed and zero skipped on each. Python 3.14.2t ran with the GIL disabled. |
| 11 | PASS | Both native release archives passed strict Twine, exit zero. Examples, links and published behavior were verified. |
| 12 | PASS | Dated 1.0.0 changelog records the bounds, Google preset change and migration details. |
| 13 | PASS | Version 1.0.0, Production/Stable, Python 3.10 to 3.14, MIT, project links and keywords, no runtime requirements. |
| 14 | PASS | 23 wheel RECORD entries and 48 regular sdist files. License and typing marker included; raw reference captures and release report excluded. |
| 15 | PASS | Ruff format and lint, strict mypy and pytest passed separately. All source files at or below 200 lines. |
| 16 | PASS | The separate reviewer checked the exact revision, four sources, both archives, eight installed runs and both mutation replays. All five lenses passed and no product findings remain. |
| 17 | Ready | Release branch `release/1.0.0`; tree and history checks clean. Merge and distribution are recorded separately. |
| 18 | PASS | 22 deliberate changes each failed a named shipped contract; baseline and restoration passed. |
| 19 | PASS | Five separate lenses checked the same revision; see below. |

## Interpreter results

| Platform and CPython | Passed | Skipped | Time | Clean install, PyPI upgrade and installed CLI |
| --- | ---: | ---: | ---: | --- |
| Windows 3.10.19 | 359 | 0 | 26.87 s | PASS |
| Windows 3.11.9 | 359 | 0 | 24.53 s | PASS |
| Windows 3.12.12 | 359 | 0 | 18.23 s | PASS |
| Windows 3.13.2 | 359 | 0 | 20.70 s | PASS |
| Windows 3.13.17 | 359 | 0 | 19.70 s | PASS |
| Windows 3.14.2 | 359 | 0 | 15.78 s | PASS |
| Windows 3.14.2t (GIL disabled) | 359 | 0 | 24.06 s | PASS |
| Ubuntu WSL 3.14.4 (unprivileged) | 359 | 0 | 11.00 s | PASS |

## Independent checks

| Lens | Result | Evidence |
| --- | --- | --- |
| A | PASS | 26 matching public signatures and values; true 0.2.0 update, five prior records across six protocols, 92 examples and both launchers. All three amended column error declarations match observed behavior. |
| B | PASS | Four pinned sources, 13 two-way Excel cases, 18,278 column bijections and 500 formula translations against openpyxl, 1,000 signed comparisons, 968 span cases, 12 boundaries and eight sheet-name controls. |
| C | PASS | 40 failing and four successful index hooks, 250 round trips, exact digit cap and area, linear 32 to 256 KiB scans, seven real closed pipes and exact TSV; first write after one cell. |
| D | PASS | Exact archives, three fresh installs including actual no-cache hash-checked PyPI upgrade, 42 launcher checks, 24 real closed pipes, and the independent installed matrix audit. |
| E | PASS | All 27 independent mutations detected. 284 selected tests passed before and after without skips, and touched files were restored byte for byte. All four shipped allocation-failure cases catch the formerly surviving mutation. |

## Spreadsheet references and limits

The four files in `tests/upstream/MANIFEST.json` pin Microsoft's A1 and R1C1
specifications, LibreOffice Calc's grid header and Google's September 2026
published limit. File lengths and hashes were verified. Excel 16.0 build 20527
produced 13 two-way conversion vectors on a synthetic workbook. Its current
grid measured 16,384 by 1,048,576, and a saved and reopened .xls measured 256
by 65,536. Two sheet-qualified outputs were compared after removing the
temporary local workbook prefix. This does not imply support for external
workbook links.

Google's announcement verifies the total of 20 million cells per spreadsheet.
The `ZZZ` column endpoint is retained preset behavior, not a new provider claim.
Presets check axes; they do not guarantee that the Cartesian product fits the
spreadsheet. With no preset, a positive coordinate can contain at most 300
decimal digits. The 301-digit boundary is rejected and an area of two maximum
axes fits within the 640-digit minimum CPython conversion setting.

## Build and installation

- Wheel: `8a0a9cf7413fa6ed3fdc3eb0b12d9a0d4b1f8c53a566d515f9c2150c37cffc94`.
- Source archive: `0ca6198d622445dc74385d3497a366e20f3bde2262687d524d99e14bbc18ff92`.
- Real PyPI 0.2.0 wheel: `1c2d7a0f58dd18939c4b73135e29736eecc8529239bbd381aec58e522783d030`.

Windows archives rebuilt byte for byte on the same interpreter. A separate
install from the source distribution reproduced all 23 expanded wheel members.
The public 0.2.0 wheel was verified by hash, removed by the upgrade to the
audited 1.0.0 wheel, and both installed launchers were tested outside the checkout.

The Ubuntu source archive is byte-identical to Windows. All 23 expanded wheel
members also match byte for byte, including RECORD. Normalizing the ZIP
creator-platform field alone makes the raw wheel bytes identical.

## Deliberate mutations (item 18)

Each change was applied and restored separately. The test in each row failed
with the change in place. The selected tests passed before and after the replay.

| ID | Deliberate bug | Contract that failed |
| --- | --- | --- |
| M01 | make A zero in bijective base 26 | `tests/test_columns.py::test_column_a_is_one` |
| M02 | drop inverse base correction | `tests/test_columns.py::test_index_one_is_a` |
| M03 | move zero-based index by one | `tests/test_columns_more.py::test_zero_based_conversions` |
| M04 | allow non-ASCII column letters | `tests/test_columns_more.py::test_is_column_never_raises` |
| M05 | accept leading zero in an A1 row | `tests/test_cell.py::test_invalid_rows[A01]` |
| M06 | translate an absolute row | `tests/test_range.py::test_offset_and_translate` |
| M07 | yield cells column-major | `tests/test_range.py::test_iteration_is_row_major` |
| M08 | accept range corners on different sheets | `tests/test_range.py::test_corners_must_share_a_sheet` |
| M09 | discard one-cell shared edges | `tests/test_range.py::test_intersection_and_overlap` |
| M10 | lose the final row of a whole-column range | `tests/test_spans_parse.py::test_spans_to_ranges` |
| M11 | reverse signed relative offsets | `tests/test_r1c1.py::test_string_helpers` |
| M12 | emit bracketed zeros instead of canonical offsets | `tests/test_r1c1.py::test_cell_to_r1c1_with_anchor[C3-RC]` |
| M13 | accept a colon and conflate 3D references | `tests/test_compat_spans_r1c1.py::test_no_sheet_name_may_contain_a_colon` |
| M14 | lose decoded embedded quotes | `tests/test_contract.py::test_quoting_round_trips_through_every_reference_type` |
| M15 | retain the outdated Google row ceiling | `tests/test_release_regressions.py::test_google_preset_uses_current_row_ceiling` |
| M16 | remove the largest column index check | `tests/test_release_regressions.py::test_oversized_axes_raise_domain_error[<lambda>4]` |
| M17 | echo invalid workbook text | `tests/test_release_regressions.py::test_user_text_is_not_in_diagnostics` |
| M18 | leak an owned descriptor after a failed redirect | `tests/test_cli_io.py::test_a_failed_redirect_closes_its_owned_descriptor` |
| M19 | consume all selected cells before the first TSV write | `tests/test_cli_io.py::test_a_closed_by_row_writer_stops_before_materializing_the_row` |
| M20 | propagate a caller hook's diagnostic | `tests/test_index_hooks.py::test_index_hook_error_message_is_fixed` |
| M21 | misstate unrestricted coordinates in help | `tests/test_cli.py::test_help_has_runnable_examples` |
| M22 | swallow a caller allocation failure as an ordinary input error | `tests/test_index_hooks.py::test_index_failure_signals_propagate_unchanged` |
