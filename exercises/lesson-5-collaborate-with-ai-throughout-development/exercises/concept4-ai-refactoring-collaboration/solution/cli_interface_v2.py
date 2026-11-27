"""
CLI Interface Module - Version 2

Displays reports in terminal with formatting.
Refactored from cli_interface_v1.py: the public API and the printed output for
valid report data are unchanged. Magic values are class constants, the repeated
report and error blocks are helper methods, and every method has type hints.
See refactoring_notes.md for each change and how it was checked.
"""

from typing import Any


class CLIInterface:
    """Terminal interface for displaying expense reports.

    Layout constants:
        REPORT_WIDTH: width of every separator line
        LABEL_WIDTH, AMOUNT_WIDTH: column widths of a report row
        INDENT: left margin of titles, rows and error messages
        SEPARATOR_HEAVY, SEPARATOR_LIGHT, ERROR_BORDER: separator characters
        REPORT_TITLES: the title printed for each report mode
        ERROR_CATEGORIES: the title printed for an error, chosen by keywords
    """

    REPORT_WIDTH = 50
    LABEL_WIDTH = 20
    AMOUNT_WIDTH = 10
    INDENT = "  "

    SEPARATOR_HEAVY = "="
    SEPARATOR_LIGHT = "-"
    ERROR_BORDER = "!"

    TOTAL_LABEL = "TOTAL"
    REPORT_TITLES: dict[str, str] = {
        "summary": "EXPENSE SUMMARY BY CATEGORY",
        "monthly": "MONTHLY EXPENSE TOTALS",
    }

    # Checked in order against the lowercased message; the first match wins.
    ERROR_CATEGORIES: tuple[tuple[str, tuple[str, ...]], ...] = (
        ("ERROR: File Not Found", ("file", "not found")),
        ("ERROR: Invalid Data", ("invalid", "value")),
    )
    GENERIC_ERROR_TITLE = "ERROR"

    def display_report(self, report_data: dict[str, Any]) -> None:
        """Display formatted report to terminal."""
        mode = report_data.get('mode', 'unknown')
        title = self.REPORT_TITLES.get(mode)
        if title is None:
            print(f"\nError: Unknown report mode '{mode}'\n")
            return

        print(self._format_header(title))
        for label, amount in sorted(report_data.get('data', {}).items()):
            print(self._format_row(label, amount))
        print(self._format_footer(report_data.get('total', 0.0)))

    def display_error(self, error: Exception | str) -> None:
        """Display error message to terminal."""
        print(self._format_error_message(str(error)))

    def _format_header(self, title: str) -> str:
        """Return the report's opening separator, title and separator."""
        heavy = self.SEPARATOR_HEAVY * self.REPORT_WIDTH
        return f"\n{heavy}\n{self.INDENT}{title}\n{heavy}"

    def _format_row(self, label: str, amount: float) -> str:
        """Return one aligned 'label  $amount' row."""
        return f"{self.INDENT}{label:{self.LABEL_WIDTH}s} ${amount:>{self.AMOUNT_WIDTH}.2f}"

    def _format_footer(self, total: float) -> str:
        """Return the closing separator, the total row and the final separator."""
        light = self.SEPARATOR_LIGHT * self.REPORT_WIDTH
        heavy = self.SEPARATOR_HEAVY * self.REPORT_WIDTH
        return f"{light}\n{self._format_row(self.TOTAL_LABEL, total)}\n{heavy}\n"

    def _format_error_message(self, msg: str) -> str:
        """Return the bordered error block, titled by the kind of error."""
        lowered = msg.lower()
        title = self.GENERIC_ERROR_TITLE
        for category_title, keywords in self.ERROR_CATEGORIES:
            if any(keyword in lowered for keyword in keywords):
                title = category_title
                break
        border = self.ERROR_BORDER * self.REPORT_WIDTH
        return f"\n{border}\n{self.INDENT}{title}\n{self.INDENT}{msg}\n{border}\n"
