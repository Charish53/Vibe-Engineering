# Architecture Plan: Expense Tracker CLI

## Problem

A command-line tool that loads expense transactions from a CSV file (date, amount, category, description) and
prints one of several reports: totals by category, totals by month, the largest expenses. New report types must be
easy to add, and invalid data must fail with a clear message.

## Alternatives considered

| Approach | Advantages | Disadvantages |
|---|---|---|
| 1. Monolithic script: one file, one function per report, `if/elif` on the report type | Fastest to write; nothing to navigate | Every new report edits the same function; loading, maths and printing can't be tested apart |
| 2. Layered package with a Strategy per report type | Each layer has one job; a new report is a new class; each part testable alone | More files and classes than the problem strictly needs today |
| 3. Plugin architecture: reports discovered at run time from a folder or entry points | Third parties could add reports without touching the code | Discovery, loading and versioning machinery for a tool with three reports: over-engineered (Lesson 2) |

## Trade-off analysis

- **Extensibility:** 2 and 3 add a report without editing existing code (Open/Closed); 1 does not.
- **Complexity:** 1 < 2 < 3. Approach 2 costs about eight small modules; approach 3 adds a discovery mechanism
  nobody has asked for.
- **Testability:** in 2, the loader, each report and the CLI are tested separately; in 1 they are not separable.
- **Risk of over-engineering:** 3 builds for requirements we don't have.

## Selected architecture

**Approach 2, the layered package.** It is the simplest design that meets the extensibility requirement. The
Strategy pattern fits because the report types share one interface and differ only in how they aggregate and format.

```
CLI (cli.py, main.py)  ->  Data (transaction_loader.py)  ->  Domain (models.py, exceptions.py)
          |                                                     ^
          +----------->  Reports (report_factory.py -> report_mode.py)

Presentation (formatters.py): shared terminal-formatting helpers, available to any layer
```

## Module design and responsibilities

| Module | Responsibility |
|---|---|
| `domain/models.py` | `Transaction` (frozen dataclass: `date`, `Decimal` amount, category, description), validated on creation |
| `domain/exceptions.py` | One exception per failure: `DataLoadError`, `ValidationError` (with the row number), `InvalidReportTypeError`, `EmptyDatasetError` |
| `data/transaction_loader.py` | `TransactionLoader` interface; `CSVTransactionLoader` handles reading, validating and converting the CSV |
| `reports/report_mode.py` | `ReportMode` interface; one strategy class per report: `CategorySummaryReport`, `MonthlyTotalsReport`, `TopExpensesReport` |
| `reports/report_factory.py` | Maps a report name (`category`, `monthly`, `top`) to its strategy; new reports register here |
| `presentation/formatters.py` | Currency, table and separator helpers for terminal output |
| `cli.py` | Parses arguments, orchestrates load -> report -> print, maps each exception to a message and an exit code |
| `main.py` | Entry point: `python main.py <file> --report <type>` |

## SOLID in this design

- **Single Responsibility:** loading, reporting, formatting and argument handling live in separate modules.
- **Open/Closed:** a new report is a new `ReportMode` subclass; no existing report class changes (the factory and
  the CLI's `--report` choices each gain one entry).
- **Liskov Substitution:** every report strategy can replace another behind `ReportMode`.
- **Dependency Inversion:** the CLI depends on the `TransactionLoader` and `ReportMode` interfaces, so a JSON or
  database loader can be added later.

## Extension points

- Add a report: subclass `ReportMode`, add it to `ReportFactory`'s registry, and add its name to the `--report`
  choices in `cli.py`.
- Add a data source: implement `TransactionLoader` (for example a JSON loader).

## Top risks and mitigations (Lessons 3 and 4)

| Risk | Impact | Prevention |
|---|---|---|
| Float rounding in money totals | Wrong totals | `Decimal` for every amount |
| A malformed row loaded silently | Wrong reports | Validate every row; fail with `ValidationError` naming the row |
| Error messages leaking system details | Information disclosure | Map each exception to a short message in `cli.py` |

## Implementation roadmap

1. Domain models and exceptions (no dependencies).
2. `CSVTransactionLoader` with its tests (`tests/test_csv_loader.py`).
3. Report strategies with their tests (`tests/test_report_modes.py`).
4. Factory and formatting helpers.
5. CLI and `main.py`, with integration tests (`tests/test_cli.py`).

Testing strategy: the tests for each module are written with the plan, before its code, so each step finishes when
its tests pass.
