# Refactoring Notes: CLI Interface v1 → v2

## Summary

`cli_interface_v1.py` worked and passed its tests, but it repeated the same report block for each mode and the
same bordered block for each kind of error, wrote its widths, separators and titles as literals, and had no type
hints. `cli_interface_v2.py` keeps the public API (`display_report`, `display_error`) and the printed output exactly
the same, and moves that repetition into named constants and small helper methods.

## Changes Applied

### Extracted magic values to class constants
- **What**: `REPORT_WIDTH`, `LABEL_WIDTH`, `AMOUNT_WIDTH`, `INDENT`, `SEPARATOR_HEAVY`, `SEPARATOR_LIGHT`,
  `ERROR_BORDER`, `TOTAL_LABEL`, `REPORT_TITLES` (one title per report mode) and `ERROR_CATEGORIES` (the error
  titles and the keywords that select them).
- **Why**: v1 repeated `50`, `20s`, `10.2f`, `"="`, `"-"`, `"!"` and the titles in every block.
- **Benefit**: one place to change the layout; a new report mode is one entry in `REPORT_TITLES`.
- **Risk**: low. A constant with the wrong value changes the output, which the comparison below would catch.
- **Validation**: the output comparison and the tests (below).

### Created `_format_error_message` helper
- **What**: one method builds the bordered error block; `display_error` prints what it returns.
- **Why**: v1 repeated the same four `print` calls in three branches, differing only in the title.
- **Benefit**: the three branches became one keyword lookup.
- **Risk**: low. The keyword order matters ("file" is checked before "invalid", as in v1).
- **Validation**: the comparison includes messages that match both keyword groups and neither.

### Added complete type hints
- **What**: every parameter and return value of every method is annotated.
- **Why**: v1 had none.
- **Benefit**: editors and type checkers can check callers.
- **Risk**: none at run time.
- **Validation**: the tests still pass.

### Split `display_report` into smaller methods
- **What**: `_format_header`, `_format_row` and `_format_footer`; `display_report` picks the title and prints the
  three parts.
- **Why**: v1's `display_report` was 33 lines with the same block written twice.
- **Benefit**: the longest method is now 12 lines, and the row format is defined once for data rows and the total.
- **Risk**: medium. Every newline has to land where v1 printed it.
- **Validation**: the output comparison below.

## Metrics Comparison

Measured over both files with Python's `ast` module. "Inside methods" counts the method bodies, not their docstrings.

| Metric | v1 | v2 | Change |
|--------|----|----|--------|
| Non-blank lines | 52 | 73 | +21 (constants and helper docstrings) |
| Methods | 2 | 6 | +4 helpers |
| String and number constants inside methods | 80 | 22 | -58 |
| Widths and separator characters (`50`, `"="`, `"-"`, `"!"`) written inside methods | 28 | 0 | all named constants |
| Type-hinted parameters and returns | 0 of 4 | 13 of 13 | complete |
| Longest method | 33 lines | 12 lines | -21 lines |

## Testing
- `pytest test_cli_interface.py -v`: 6 passed against v2 (the test file uses v2 once it exists, else v1), with no
  change to the tests.
- No behaviour change for valid report data: v1 and v2 printed identical output for 14 inputs (summary and monthly reports, an empty
  report, a report with no data key, a long label, an unknown mode, a report with no mode, and seven errors covering
  each title).
- Backward compatible: same class name, same public methods, same arguments.
