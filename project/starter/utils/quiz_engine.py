"""Quiz engine with Strategy and Factory patterns."""

import random
from abc import ABC, abstractmethod
from copy import deepcopy
from typing import Any, Dict, List, Type


class QuizMode(ABC):
    """Abstract base class for quiz modes (Strategy Pattern)."""

    def __init__(self, flashcards: List[Dict[str, str]]) -> None:
        """Initialize quiz mode with flashcards.

        Args:
            flashcards: List of flashcard dictionaries with "front" and "back"
        """
        self.flashcards = deepcopy(flashcards)
        self.stats = {
            "total": len(flashcards),
            "correct": 0,
            "incorrect": 0,
            "current_index": 0,
        }

    @abstractmethod
    def get_next_card(self) -> Dict[str, str] | None:
        """Get the next flashcard to display.

        Returns:
            Next card dictionary or None if quiz is complete
        """
        pass

    @abstractmethod
    def mark_correct(self) -> None:
        """Mark current card as answered correctly."""
        pass

    @abstractmethod
    def mark_incorrect(self) -> None:
        """Mark current card as answered incorrectly."""
        pass

    def is_complete(self) -> bool:
        """Check if quiz is complete.

        Returns:
            True if all cards have been answered
        """
        return self.stats["correct"] + self.stats["incorrect"] == self.stats["total"]

    def get_stats(self) -> Dict[str, Any]:
        """Get current quiz statistics.

        Returns:
            Dictionary with quiz statistics
        """
        return deepcopy(self.stats)


class SequentialMode(QuizMode):
    """Sequential quiz mode - cards in order (Strategy)."""

    def get_next_card(self) -> Dict[str, str] | None:
        """Get next card in sequential order.

        Returns:
            Next card or None if quiz is complete
        """
        if self.is_complete():
            return None

        card = self.flashcards[self.stats["current_index"]]
        return card

    def mark_correct(self) -> None:
        """Mark current card correct and move to next."""
        self.stats["correct"] += 1
        self.stats["current_index"] += 1

    def mark_incorrect(self) -> None:
        """Mark current card incorrect and move to next."""
        self.stats["incorrect"] += 1
        self.stats["current_index"] += 1


class RandomMode(QuizMode):
    """Random quiz mode - shuffled order (Strategy)."""

    def __init__(self, flashcards: List[Dict[str, str]]) -> None:
        """Initialize random mode and shuffle cards.

        Args:
            flashcards: List of flashcard dictionaries
        """
        super().__init__(flashcards)
        random.shuffle(self.flashcards)

    def get_next_card(self) -> Dict[str, str] | None:
        """Get next card in shuffled order.

        Returns:
            Next card or None if quiz is complete
        """
        if self.is_complete():
            return None

        card = self.flashcards[self.stats["current_index"]]
        return card

    def mark_correct(self) -> None:
        """Mark current card correct and move to next."""
        self.stats["correct"] += 1
        self.stats["current_index"] += 1

    def mark_incorrect(self) -> None:
        """Mark current card incorrect and move to next."""
        self.stats["incorrect"] += 1
        self.stats["current_index"] += 1


class AdaptiveMode(QuizMode):
    """Adaptive quiz mode - prioritize incorrect answers (Strategy)."""

    def __init__(self, flashcards: List[Dict[str, str]]) -> None:
        """Initialize adaptive mode.

        Args:
            flashcards: List of flashcard dictionaries
        """
        super().__init__(flashcards)
        self.incorrect_indices: set[int] = set()
        self.current_card_index: int | None = None
        self.first_pass_complete = False

    def is_complete(self) -> bool:
        """Check if quiz is complete.

        Returns:
            True if all cards have been answered correctly
        """
        return (
            self.stats["current_index"] >= self.stats["total"]
            and len(self.incorrect_indices) == 0
        )

    def get_next_card(self) -> Dict[str, str] | None:
        """Get next card, prioritizing incorrect answers after first pass.

        Returns:
            Next card or None if quiz is complete
        """
        if self.is_complete():
            return None

        if self.stats["current_index"] < self.stats["total"]:
            self.current_card_index = self.stats["current_index"]
        elif self.incorrect_indices:
            self.current_card_index = next(iter(self.incorrect_indices))
        else:
            return None

        return self.flashcards[self.current_card_index]

    def mark_correct(self) -> None:
        """Mark current card correct."""
        if self.current_card_index is not None:
            self.stats["correct"] += 1
            self.incorrect_indices.discard(self.current_card_index)
            if self.current_card_index == self.stats["current_index"]:
                self.stats["current_index"] += 1

    def mark_incorrect(self) -> None:
        """Mark current card incorrect and re-queue it."""
        if self.current_card_index is not None:
            self.stats["incorrect"] += 1
            self.incorrect_indices.add(self.current_card_index)
            if self.current_card_index == self.stats["current_index"]:
                self.stats["current_index"] += 1


class QuizModeFactory:
    """Factory for creating quiz mode instances (Factory Pattern)."""

    _modes: Dict[str, Type[QuizMode]] = {
        "sequential": SequentialMode,
        "random": RandomMode,
        "adaptive": AdaptiveMode,
    }

    @staticmethod
    def create_mode(mode_name: str, flashcards: List[Dict[str, str]]) -> QuizMode:
        """Create a quiz mode instance.

        Args:
            mode_name: Name of the quiz mode (sequential, random, adaptive)
            flashcards: List of flashcard dictionaries

        Returns:
            Instance of the requested quiz mode

        Raises:
            ValueError: If mode_name is not supported
        """
        mode_class = QuizModeFactory._modes.get(mode_name.lower())
        if not mode_class:
            supported = ", ".join(QuizModeFactory._modes.keys())
            raise ValueError(
                f"Unknown mode: {mode_name}. " f"Supported modes: {supported}"
            )
        return mode_class(flashcards)

    @staticmethod
    def get_supported_modes() -> List[str]:
        """Get list of supported quiz modes.

        Returns:
            List of mode names
        """
        return list(QuizModeFactory._modes.keys())
