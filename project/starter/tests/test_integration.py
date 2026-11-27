"""Integration tests for the flashcard quizzer application."""

import json
import tempfile
from pathlib import Path
from typing import Generator

import pytest

from utils.flashcard_loader import load_flashcards
from utils.quiz_engine import QuizModeFactory


@pytest.fixture
def test_deck() -> Generator[str, None, None]:
    """Create a temporary test deck file."""
    cards = [
        {"front": "What is 2+2?", "back": "4"},
        {"front": "What is capital of France?", "back": "Paris"},
        {"front": "What is 10/2?", "back": "5"},
    ]

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(cards, f)
        temp_path = f.name

    yield temp_path

    Path(temp_path).unlink()


@pytest.fixture
def test_deck_object_format() -> Generator[str, None, None]:
    """Create a temporary test deck file in object format."""
    data = {
        "cards": [
            {"front": "Python type hint for list", "back": "List"},
            {"front": "Python type hint for dict", "back": "Dict"},
            {"front": "Python type hint for optional", "back": "Optional"},
        ]
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(data, f)
        temp_path = f.name

    yield temp_path

    Path(temp_path).unlink()


class TestFullSessionSequential:
    """Test full quiz session in sequential mode."""

    def test_full_session_all_correct(self, test_deck: str) -> None:
        """Test complete session with all answers correct."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("sequential", cards)

        total_questions = 0
        while not quiz.is_complete():
            card = quiz.get_next_card()
            assert card is not None
            total_questions += 1
            quiz.mark_correct()

        stats = quiz.get_stats()
        assert stats["correct"] == 3
        assert stats["incorrect"] == 0
        assert stats["total"] == 3
        assert total_questions == 3

    def test_full_session_mixed_answers(self, test_deck: str) -> None:
        """Test complete session with mixed correct/incorrect."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("sequential", cards)

        quiz.get_next_card()
        quiz.mark_correct()

        quiz.get_next_card()
        quiz.mark_incorrect()

        quiz.get_next_card()
        quiz.mark_correct()

        stats = quiz.get_stats()
        assert stats["correct"] == 2
        assert stats["incorrect"] == 1
        assert quiz.is_complete()

    def test_full_session_all_incorrect(self, test_deck: str) -> None:
        """Test complete session with all answers incorrect."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("sequential", cards)

        while not quiz.is_complete():
            quiz.get_next_card()
            quiz.mark_incorrect()

        stats = quiz.get_stats()
        assert stats["correct"] == 0
        assert stats["incorrect"] == 3


class TestFullSessionRandom:
    """Test full quiz session in random mode."""

    def test_full_session_random_completes(self, test_deck: str) -> None:
        """Test random mode quiz completes successfully."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("random", cards)

        total_questions = 0
        while not quiz.is_complete():
            card = quiz.get_next_card()
            assert card is not None
            total_questions += 1
            if total_questions % 2 == 0:
                quiz.mark_correct()
            else:
                quiz.mark_incorrect()

        stats = quiz.get_stats()
        assert stats["total"] == 3
        assert stats["correct"] + stats["incorrect"] == 3

    def test_random_mode_uses_all_cards_integration(self, test_deck: str) -> None:
        """Test random mode uses all cards in full session."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("random", cards)

        seen_questions = set()
        while not quiz.is_complete():
            card = quiz.get_next_card()
            seen_questions.add(card["front"])
            quiz.mark_correct()

        assert len(seen_questions) == 3


class TestFullSessionAdaptive:
    """Test full quiz session in adaptive mode."""

    def test_adaptive_session_repeats_incorrect(self, test_deck: str) -> None:
        """Test adaptive mode repeats incorrect answers."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("adaptive", cards)

        card1 = quiz.get_next_card()
        q1 = card1["front"]
        quiz.mark_incorrect()

        _ = quiz.get_next_card()
        quiz.mark_correct()

        _ = quiz.get_next_card()
        quiz.mark_correct()

        back_to_q1 = quiz.get_next_card()
        assert back_to_q1["front"] == q1

        quiz.mark_correct()
        assert quiz.is_complete()

    def test_adaptive_session_all_correct(self, test_deck: str) -> None:
        """Test adaptive mode with all correct answers."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("adaptive", cards)

        while not quiz.is_complete():
            quiz.get_next_card()
            quiz.mark_correct()

        stats = quiz.get_stats()
        assert stats["correct"] == 3
        assert stats["incorrect"] == 0

    def test_adaptive_session_multiple_attempts(self, test_deck: str) -> None:
        """Test adaptive mode with cards needing multiple attempts."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("adaptive", cards)

        _ = quiz.get_next_card()
        quiz.mark_incorrect()

        _ = quiz.get_next_card()
        quiz.mark_incorrect()

        _ = quiz.get_next_card()
        quiz.mark_correct()

        _ = quiz.get_next_card()
        quiz.mark_incorrect()

        total_attempts = 4
        while not quiz.is_complete() and total_attempts < 20:
            quiz.get_next_card()
            quiz.mark_correct()
            total_attempts += 1

        stats = quiz.get_stats()
        assert quiz.is_complete()
        assert stats["total"] == 3


class TestDataLoadingIntegration:
    """Test integration of data loading with quiz."""

    def test_load_and_quiz_array_format(self, test_deck: str) -> None:
        """Test loading array format and running quiz."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("sequential", cards)

        while not quiz.is_complete():
            card = quiz.get_next_card()
            assert "front" in card
            assert "back" in card
            quiz.mark_correct()

        assert quiz.get_stats()["correct"] == 3

    def test_load_and_quiz_object_format(self, test_deck_object_format: str) -> None:
        """Test loading object format and running quiz."""
        cards = load_flashcards(test_deck_object_format)
        quiz = QuizModeFactory.create_mode("sequential", cards)

        total = 0
        while not quiz.is_complete():
            card = quiz.get_next_card()
            assert "front" in card
            assert "back" in card
            quiz.mark_correct()
            total += 1

        assert total == 3

    def test_all_modes_with_same_data(self, test_deck: str) -> None:
        """Test all quiz modes work with same flashcard data."""
        cards = load_flashcards(test_deck)

        for mode in ["sequential", "random", "adaptive"]:
            quiz = QuizModeFactory.create_mode(mode, cards)

            while not quiz.is_complete():
                quiz.get_next_card()
                quiz.mark_correct()

            stats = quiz.get_stats()
            assert stats["total"] == 3
            assert stats["correct"] == 3


class TestQuizStatisticsCalculation:
    """Test quiz statistics are calculated correctly."""

    def test_accuracy_calculation_perfect(self, test_deck: str) -> None:
        """Test accuracy calculation with perfect score."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("sequential", cards)

        while not quiz.is_complete():
            quiz.get_next_card()
            quiz.mark_correct()

        stats = quiz.get_stats()
        accuracy = stats["correct"] / stats["total"] * 100 if stats["total"] > 0 else 0
        assert accuracy == 100.0

    def test_accuracy_calculation_partial(self, test_deck: str) -> None:
        """Test accuracy calculation with partial score."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("sequential", cards)

        quiz.get_next_card()
        quiz.mark_correct()
        quiz.get_next_card()
        quiz.mark_incorrect()
        quiz.get_next_card()
        quiz.mark_correct()

        stats = quiz.get_stats()
        accuracy = stats["correct"] / stats["total"] * 100 if stats["total"] > 0 else 0
        assert abs(accuracy - 66.67) < 0.1

    def test_accuracy_calculation_zero(self, test_deck: str) -> None:
        """Test accuracy calculation with zero score."""
        cards = load_flashcards(test_deck)
        quiz = QuizModeFactory.create_mode("sequential", cards)

        while not quiz.is_complete():
            quiz.get_next_card()
            quiz.mark_incorrect()

        stats = quiz.get_stats()
        accuracy = stats["correct"] / stats["total"] * 100 if stats["total"] > 0 else 0
        assert accuracy == 0.0


class TestQuizModeConsistency:
    """Test consistency across different quiz scenarios."""

    def test_sequential_then_random_independent(self, test_deck: str) -> None:
        """Test sequential and random modes are independent."""
        cards = load_flashcards(test_deck)

        seq_quiz = QuizModeFactory.create_mode("sequential", cards)
        rand_quiz = QuizModeFactory.create_mode("random", cards)

        seq_quiz.get_next_card()
        seq_quiz.mark_correct()

        seq_stats_after = seq_quiz.get_stats()
        rand_stats_after = rand_quiz.get_stats()

        assert seq_stats_after["correct"] == 1
        assert rand_stats_after["correct"] == 0

    def test_different_modes_same_success_rate(self, test_deck: str) -> None:
        """Test different modes produce same final stats if all correct."""
        cards = load_flashcards(test_deck)

        for mode_name in ["sequential", "random", "adaptive"]:
            quiz = QuizModeFactory.create_mode(mode_name, cards)

            while not quiz.is_complete():
                quiz.get_next_card()
                quiz.mark_correct()

            stats = quiz.get_stats()
            assert stats["correct"] == 3, f"{mode_name} mode failed"
            assert stats["incorrect"] == 0
            assert stats["total"] == 3
