"""
Interface definitions for the expense tracker, from the architecture plan.

These are the contracts every implementation follows. The package
(expense_tracker/) defines the same interfaces in
expense_tracker/data/transaction_loader.py and expense_tracker/reports/report_mode.py.
"""

from abc import ABC, abstractmethod
from typing import List

from expense_tracker.domain.models import Transaction


class TransactionLoader(ABC):
    """Interface for loading and validating transactions from a data source.

    Implementations read the source, validate every record, and return
    Transaction objects in source order.

    Raises (from load):
        DataLoadError: the source is missing, unreadable or empty
        ValidationError: a record breaks a rule; carries the row number
    """

    @abstractmethod
    def load(self, source: str) -> List[Transaction]:
        """Load and validate all transactions from the source."""

    @abstractmethod
    def validate_source(self, source: str) -> bool:
        """Return True if the source exists and is readable, without loading it."""


class ReportMode(ABC):
    """Interface for a report strategy (Strategy pattern).

    Each report type implements this interface, so the CLI can use any
    report without knowing which one it is, and new reports can be added
    without changing existing code (Open/Closed principle).

    Raises (from process_transactions):
        EmptyDatasetError: the transaction list is empty
    """

    @abstractmethod
    def process_transactions(self, transactions: List[Transaction]) -> str:
        """Aggregate the transactions and return the formatted report text."""

    @abstractmethod
    def get_report_name(self) -> str:
        """Return a short human-readable name for the report."""
