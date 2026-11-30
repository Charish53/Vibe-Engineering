"""Tests for main module - run_quiz, display_stats, and main()."""

import json
import tempfile
from pathlib import Path
from typing import Generator
from unittest.mock import MagicMock, patch

import pytest

from main import display_stats, main, run_quiz
from utils.flashcard_loader import load_flashcards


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
def missing_file() -> str:
    """Return path to a non-existent file."""
    return "/nonexistent/path/to/file.json"


@pytest.fixture
def malformed_json_file() -> Generator[str, None, None]:
    """Create a temporary file with malformed JSON."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        f.write("{ invalid json }")
        temp_path = f.name

    yield temp_path

    Path(temp_path).unlink()


class TestRunQuizBasic:
    """Test run_quiz function with basic scenarios."""

    def test_run_quiz_all_correct_answers(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test run_quiz with all correct answers."""
        flashcards = load_flashcards(test_deck)
        answers = ["4", "Paris", "5"]
        answer_iter = iter(answers)

        monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))

        stats = run_quiz("sequential", flashcards)

        assert stats["correct"] == 3
        assert stats["incorrect"] == 0
        assert stats["total"] == 3

        captured = capsys.readouterr()
        assert "✓ Correct!" in captured.out
        assert "Quiz Complete!" in captured.out

    def test_run_quiz_all_incorrect_answers(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test run_quiz with all incorrect answers."""
        flashcards = load_flashcards(test_deck)
        answers = ["wrong1", "wrong2", "wrong3"]
        answer_iter = iter(answers)

        monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))

        stats = run_quiz("sequential", flashcards)

        assert stats["correct"] == 0
        assert stats["incorrect"] == 3
        assert stats["total"] == 3

        captured = capsys.readouterr()
        assert "✗ Incorrect" in captured.out

    def test_run_quiz_mixed_answers(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test run_quiz with mix of correct and incorrect answers."""
        flashcards = load_flashcards(test_deck)
        answers = ["4", "wrong", "5"]
        answer_iter = iter(answers)

        monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))

        stats = run_quiz("sequential", flashcards)

        assert stats["correct"] == 2
        assert stats["incorrect"] == 1
        assert stats["total"] == 3

        captured = capsys.readouterr()
        assert "✓ Correct!" in captured.out
        assert "✗ Incorrect" in captured.out

    def test_run_quiz_case_insensitive(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test run_quiz handles case-insensitive answers."""
        flashcards = load_flashcards(test_deck)
        answers = ["4", "paris", "5"]
        answer_iter = iter(answers)

        monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))

        stats = run_quiz("sequential", flashcards)

        assert stats["correct"] == 3
        assert stats["incorrect"] == 0

    def test_run_quiz_exit_command(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test run_quiz with exit command."""
        flashcards = load_flashcards(test_deck)
        answers = ["4", "exit"]
        answer_iter = iter(answers)

        monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))

        stats = run_quiz("sequential", flashcards)

        assert stats["correct"] == 1
        assert stats["incorrect"] == 0

        captured = capsys.readouterr()
        assert "Quiz exited by user" in captured.out

    def test_run_quiz_sequential_mode(self, test_deck: str, monkeypatch) -> None:
        """Test run_quiz works with sequential mode."""
        flashcards = load_flashcards(test_deck)
        answers_list = ["4", "Paris", "5"]

        def make_input_func(answers):
            answer_iter = iter(answers)
            return lambda _: next(answer_iter)

        monkeypatch.setattr("builtins.input", make_input_func(answers_list))

        stats = run_quiz("sequential", flashcards)

        assert stats["total"] == 3
        assert stats["correct"] == 3
        assert stats["incorrect"] == 0

    def test_run_quiz_random_mode(self, test_deck: str, monkeypatch) -> None:
        """Test run_quiz works with random mode."""
        flashcards = load_flashcards(test_deck)

        def input_all_correct(_):
            # For random mode, we just answer correctly to all questions
            # Don't assume order
            return "correct_answer"

        monkeypatch.setattr("builtins.input", input_all_correct)

        stats = run_quiz("random", flashcards)

        assert stats["total"] == 3
        assert stats["incorrect"] == 3  # All will be incorrect since we give the same answer
        assert stats["correct"] == 0

    def test_run_quiz_adaptive_mode(self, test_deck: str, monkeypatch) -> None:
        """Test run_quiz works with adaptive mode."""
        flashcards = load_flashcards(test_deck)
        answers_list = ["4", "Paris", "5"]

        def make_input_func(answers):
            answer_iter = iter(answers)
            return lambda _: next(answer_iter)

        monkeypatch.setattr("builtins.input", make_input_func(answers_list))

        stats = run_quiz("adaptive", flashcards)

        assert stats["total"] == 3
        assert stats["correct"] == 3
        assert stats["incorrect"] == 0


class TestRunQuizKeyboardInterrupt:
    """Test run_quiz handles KeyboardInterrupt."""

    def test_run_quiz_keyboard_interrupt(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test run_quiz handles KeyboardInterrupt gracefully."""
        flashcards = load_flashcards(test_deck)
        call_count = [0]

        def input_with_interrupt(_):
            call_count[0] += 1
            if call_count[0] > 1:
                raise KeyboardInterrupt()
            return "4"

        monkeypatch.setattr("builtins.input", input_with_interrupt)

        stats = run_quiz("sequential", flashcards)

        assert stats["correct"] == 1
        assert stats["total"] == 3

        captured = capsys.readouterr()
        assert "Quiz interrupted" in captured.out

    def test_run_quiz_keyboard_interrupt_on_first_card(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test KeyboardInterrupt on the first card."""
        flashcards = load_flashcards(test_deck)

        def input_raises_interrupt(_):
            raise KeyboardInterrupt()

        monkeypatch.setattr("builtins.input", input_raises_interrupt)

        stats = run_quiz("sequential", flashcards)

        assert stats["correct"] == 0
        assert stats["incorrect"] == 0

        captured = capsys.readouterr()
        assert "Quiz interrupted" in captured.out


class TestDisplayStats:
    """Test display_stats function."""

    def test_display_stats_perfect_score(self, capsys) -> None:
        """Test display_stats with perfect score."""
        stats = {"total": 3, "correct": 3, "incorrect": 0}
        display_stats(stats)

        captured = capsys.readouterr()
        assert "Total Questions: 3" in captured.out
        assert "Correct: 3" in captured.out
        assert "Incorrect: 0" in captured.out
        assert "Accuracy: 100.0%" in captured.out
        assert "Quiz Statistics" in captured.out

    def test_display_stats_partial_score(self, capsys) -> None:
        """Test display_stats with partial score."""
        stats = {"total": 3, "correct": 2, "incorrect": 1}
        display_stats(stats)

        captured = capsys.readouterr()
        assert "Total Questions: 3" in captured.out
        assert "Correct: 2" in captured.out
        assert "Incorrect: 1" in captured.out
        assert "Accuracy: 66.7%" in captured.out

    def test_display_stats_zero_score(self, capsys) -> None:
        """Test display_stats with zero score."""
        stats = {"total": 3, "correct": 0, "incorrect": 3}
        display_stats(stats)

        captured = capsys.readouterr()
        assert "Total Questions: 3" in captured.out
        assert "Correct: 0" in captured.out
        assert "Incorrect: 3" in captured.out
        assert "Accuracy: 0.0%" in captured.out

    def test_display_stats_one_question(self, capsys) -> None:
        """Test display_stats with single question."""
        stats = {"total": 1, "correct": 1, "incorrect": 0}
        display_stats(stats)

        captured = capsys.readouterr()
        assert "Total Questions: 1" in captured.out
        assert "Accuracy: 100.0%" in captured.out

    def test_display_stats_adaptive_mode_with_multiple_attempts(self, capsys) -> None:
        """Test display_stats reflects multiple attempts in adaptive mode."""
        # In adaptive mode, you can have more attempts than total cards
        # If you answered 3 cards with 1 wrong attempt, 1 correct attempt on
        # the same card, the stats should show correct:3, incorrect:1
        # Accuracy should be 3/4 = 75%, NOT 3/3 = 100%
        stats = {"total": 3, "correct": 3, "incorrect": 1}
        display_stats(stats)

        captured = capsys.readouterr()
        # With the fix, accuracy should be calculated as correct/(correct+incorrect)
        # 3 / (3 + 1) = 3/4 = 75%
        assert "Accuracy: 75.0%" in captured.out


class TestMain:
    """Test main() function."""

    def test_main_success_with_stats(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test main() with valid file and stats flag."""
        flashcards = load_flashcards(test_deck)
        answers = ["4", "Paris", "5"]
        answer_iter = iter(answers)

        monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))
        monkeypatch.setattr(
            "sys.argv", ["main.py", "-f", test_deck, "--stats"]
        )

        result = main()

        assert result == 0

        captured = capsys.readouterr()
        assert "Quiz Statistics" in captured.out
        assert "Accuracy: 100.0%" in captured.out

    def test_main_success_without_stats(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test main() without stats flag."""
        flashcards = load_flashcards(test_deck)
        answers = ["4", "Paris", "5"]
        answer_iter = iter(answers)

        monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))
        monkeypatch.setattr(
            "sys.argv", ["main.py", "-f", test_deck]
        )

        result = main()

        assert result == 0

        captured = capsys.readouterr()
        assert "Quiz Statistics" not in captured.out

    def test_main_missing_file(self, missing_file: str, monkeypatch, capsys) -> None:
        """Test main() returns 1 when file is missing."""
        monkeypatch.setattr(
            "sys.argv", ["main.py", "-f", missing_file]
        )

        result = main()

        assert result == 1

        captured = capsys.readouterr()
        assert "Error:" in captured.out

    def test_main_malformed_json(self, malformed_json_file: str, monkeypatch, capsys) -> None:
        """Test main() returns 1 when JSON is malformed."""
        monkeypatch.setattr(
            "sys.argv", ["main.py", "-f", malformed_json_file]
        )

        result = main()

        assert result == 1

        captured = capsys.readouterr()
        assert "Error:" in captured.out

    def test_main_bad_quiz_mode(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test main() returns 1 when given invalid quiz mode."""
        monkeypatch.setattr(
            "sys.argv", ["main.py", "-f", test_deck, "-m", "invalid_mode"]
        )

        result = main()

        assert result == 1

        captured = capsys.readouterr()
        # Argparse errors go to stderr
        assert "error" in captured.err or "Error" in captured.out

    def test_main_sequential_mode(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test main() with sequential mode."""
        answers = ["4", "Paris", "5"]
        answer_iter = iter(answers)

        monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))
        monkeypatch.setattr(
            "sys.argv", ["main.py", "-f", test_deck, "-m", "sequential"]
        )

        result = main()

        assert result == 0

    def test_main_random_mode(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test main() with random mode."""
        answers = ["4", "Paris", "5"]
        answer_iter = iter(answers)

        monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))
        monkeypatch.setattr(
            "sys.argv", ["main.py", "-f", test_deck, "-m", "random"]
        )

        result = main()

        assert result == 0

    def test_main_adaptive_mode(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test main() with adaptive mode."""
        answers = ["4", "Paris", "5"]
        answer_iter = iter(answers)

        monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))
        monkeypatch.setattr(
            "sys.argv", ["main.py", "-f", test_deck, "-m", "adaptive"]
        )

        result = main()

        assert result == 0

    def test_main_no_file_argument(self, monkeypatch, capsys) -> None:
        """Test main() returns 1 when file argument is missing."""
        monkeypatch.setattr("sys.argv", ["main.py"])

        result = main()

        assert result == 1

    def test_main_keyboard_interrupt_during_quiz(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test main() handles KeyboardInterrupt during quiz."""
        def input_with_interrupt(_):
            raise KeyboardInterrupt()

        monkeypatch.setattr("builtins.input", input_with_interrupt)
        monkeypatch.setattr(
            "sys.argv", ["main.py", "-f", test_deck, "--stats"]
        )

        result = main()

        assert result == 0

        captured = capsys.readouterr()
        assert "Quiz interrupted" in captured.out

    def test_main_all_incorrect_with_stats(self, test_deck: str, monkeypatch, capsys) -> None:
        """Test main() displays stats for all incorrect answers."""
        answers = ["wrong1", "wrong2", "wrong3"]
        answer_iter = iter(answers)

        monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))
        monkeypatch.setattr(
            "sys.argv", ["main.py", "-f", test_deck, "--stats"]
        )

        result = main()

        assert result == 0

        captured = capsys.readouterr()
        assert "Accuracy: 0.0%" in captured.out
        assert "Correct: 0" in captured.out
        assert "Incorrect: 3" in captured.out


class TestAdaptiveAccuracy:
    """Test accuracy calculation in adaptive mode with multiple attempts."""

    def test_adaptive_accuracy_one_wrong_one_right(self, monkeypatch, capsys) -> None:
        """Test adaptive mode accuracy drops below 100% after wrong answer."""
        cards = [
            {"front": "Q1", "back": "A1"},
            {"front": "Q2", "back": "A2"},
        ]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            flashcards = load_flashcards(temp_path)

            # First attempt: wrong on Q1, correct on Q2
            # Then: correct on Q1
            answers = ["wrong", "A2", "A1"]
            answer_iter = iter(answers)

            monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))

            stats = run_quiz("adaptive", flashcards)

            assert stats["correct"] == 2
            assert stats["incorrect"] == 1

            # Accuracy should be 2/(2+1) = 66.7%, not 2/2 = 100%
            captured = capsys.readouterr()

            display_stats(stats)
            captured = capsys.readouterr()

            assert "Accuracy: 66.7%" in captured.out
        finally:
            Path(temp_path).unlink()

    def test_adaptive_accuracy_multiple_wrong_attempts(self, monkeypatch, capsys) -> None:
        """Test adaptive mode accuracy with multiple attempts on same card."""
        cards = [
            {"front": "Q1", "back": "A1"},
            {"front": "Q2", "back": "A2"},
        ]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            flashcards = load_flashcards(temp_path)

            # Q1: wrong, wrong, correct (3 attempts)
            # Q2: correct (1 attempt)
            # Total: 4 attempts, 2 correct
            answers = ["wrong", "A2", "wrong", "A1"]
            answer_iter = iter(answers)

            monkeypatch.setattr("builtins.input", lambda _: next(answer_iter))

            stats = run_quiz("adaptive", flashcards)

            assert stats["correct"] == 2
            assert stats["incorrect"] == 2

            # Accuracy should be 2/(2+2) = 50%
            display_stats(stats)
            captured = capsys.readouterr()

            assert "Accuracy: 50.0%" in captured.out
        finally:
            Path(temp_path).unlink()
