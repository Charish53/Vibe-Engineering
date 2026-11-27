"""Tests for quiz engine and design patterns."""

import pytest

from utils.quiz_engine import (
    AdaptiveMode,
    QuizMode,
    QuizModeFactory,
    RandomMode,
    SequentialMode,
)


@pytest.fixture
def sample_flashcards() -> list[dict[str, str]]:
    """Provide sample flashcards for tests."""
    return [
        {"front": "Q1", "back": "A1"},
        {"front": "Q2", "back": "A2"},
        {"front": "Q3", "back": "A3"},
    ]


class TestQuizModeFactory:
    """Test factory pattern for quiz mode creation."""

    def test_factory_create_sequential_mode(self, sample_flashcards: list) -> None:
        """Test factory creates sequential mode."""
        mode = QuizModeFactory.create_mode("sequential", sample_flashcards)
        assert isinstance(mode, SequentialMode)

    def test_factory_create_random_mode(self, sample_flashcards: list) -> None:
        """Test factory creates random mode."""
        mode = QuizModeFactory.create_mode("random", sample_flashcards)
        assert isinstance(mode, RandomMode)

    def test_factory_create_adaptive_mode(self, sample_flashcards: list) -> None:
        """Test factory creates adaptive mode."""
        mode = QuizModeFactory.create_mode("adaptive", sample_flashcards)
        assert isinstance(mode, AdaptiveMode)

    def test_factory_case_insensitive(self, sample_flashcards: list) -> None:
        """Test factory is case-insensitive."""
        mode1 = QuizModeFactory.create_mode("SEQUENTIAL", sample_flashcards)
        mode2 = QuizModeFactory.create_mode("Random", sample_flashcards)
        mode3 = QuizModeFactory.create_mode("ADAPTIVE", sample_flashcards)

        assert isinstance(mode1, SequentialMode)
        assert isinstance(mode2, RandomMode)
        assert isinstance(mode3, AdaptiveMode)

    def test_factory_invalid_mode(self, sample_flashcards: list) -> None:
        """Test factory raises error for invalid mode."""
        with pytest.raises(ValueError, match="Unknown mode"):
            QuizModeFactory.create_mode("invalid", sample_flashcards)

    def test_factory_get_supported_modes(self) -> None:
        """Test factory returns list of supported modes."""
        modes = QuizModeFactory.get_supported_modes()
        assert len(modes) == 3
        assert "sequential" in modes
        assert "random" in modes
        assert "adaptive" in modes


class TestSequentialMode:
    """Test sequential quiz mode."""

    def test_sequential_mode_order(self, sample_flashcards: list) -> None:
        """Test sequential mode presents cards in order."""
        mode = SequentialMode(sample_flashcards)

        card1 = mode.get_next_card()
        assert card1["front"] == "Q1"

        mode.mark_correct()

        card2 = mode.get_next_card()
        assert card2["front"] == "Q2"

        mode.mark_correct()

        card3 = mode.get_next_card()
        assert card3["front"] == "Q3"

    def test_sequential_mode_complete(self, sample_flashcards: list) -> None:
        """Test sequential mode quiz completion."""
        mode = SequentialMode(sample_flashcards)

        assert not mode.is_complete()

        for _ in range(len(sample_flashcards)):
            card = mode.get_next_card()
            assert card is not None
            mode.mark_correct()

        assert mode.is_complete()

    def test_sequential_mode_returns_none_when_complete(
        self, sample_flashcards: list
    ) -> None:
        """Test sequential mode returns None when complete."""
        mode = SequentialMode(sample_flashcards)

        for _ in range(len(sample_flashcards)):
            mode.get_next_card()
            mode.mark_correct()

        assert mode.get_next_card() is None

    def test_sequential_mode_stats_tracking(self, sample_flashcards: list) -> None:
        """Test sequential mode tracks statistics."""
        mode = SequentialMode(sample_flashcards)

        stats = mode.get_stats()
        assert stats["total"] == 3
        assert stats["correct"] == 0
        assert stats["incorrect"] == 0

        mode.get_next_card()
        mode.mark_correct()

        stats = mode.get_stats()
        assert stats["correct"] == 1
        assert stats["incorrect"] == 0

        mode.get_next_card()
        mode.mark_incorrect()

        stats = mode.get_stats()
        assert stats["correct"] == 1
        assert stats["incorrect"] == 1

    def test_sequential_mode_does_not_modify_input(
        self, sample_flashcards: list
    ) -> None:
        """Test sequential mode doesn't modify input flashcards."""
        original_copy = [card.copy() for card in sample_flashcards]
        mode = SequentialMode(sample_flashcards)

        while not mode.is_complete():
            mode.get_next_card()
            mode.mark_correct()

        assert sample_flashcards == original_copy


class TestRandomMode:
    """Test random quiz mode."""

    def test_random_mode_uses_all_cards(self, sample_flashcards: list) -> None:
        """Test random mode uses all cards."""
        mode = RandomMode(sample_flashcards)

        cards_seen = set()
        while not mode.is_complete():
            card = mode.get_next_card()
            cards_seen.add(card["front"])
            mode.mark_correct()

        assert len(cards_seen) == 3
        assert cards_seen == {"Q1", "Q2", "Q3"}

    def test_random_mode_shuffled_order(self, sample_flashcards: list) -> None:
        """Test random mode presents cards in different order."""
        orderings = []

        for _ in range(10):
            mode = RandomMode(sample_flashcards)
            ordering = []
            while not mode.is_complete():
                card = mode.get_next_card()
                ordering.append(card["front"])
                mode.mark_correct()
            orderings.append(ordering)

        assert len(set(tuple(o) for o in orderings)) > 1

    def test_random_mode_completes(self, sample_flashcards: list) -> None:
        """Test random mode quiz completion."""
        mode = RandomMode(sample_flashcards)

        assert not mode.is_complete()

        for _ in range(len(sample_flashcards)):
            card = mode.get_next_card()
            assert card is not None
            mode.mark_correct()

        assert mode.is_complete()

    def test_random_mode_returns_none_when_complete(
        self, sample_flashcards: list
    ) -> None:
        """Test random mode returns None when complete."""
        mode = RandomMode(sample_flashcards)

        for _ in range(len(sample_flashcards)):
            mode.get_next_card()
            mode.mark_correct()

        assert mode.get_next_card() is None


class TestAdaptiveMode:
    """Test adaptive quiz mode."""

    def test_adaptive_mode_prioritizes_incorrect(self, sample_flashcards: list) -> None:
        """Test adaptive mode repeats incorrect answers."""
        mode = AdaptiveMode(sample_flashcards)

        card1 = mode.get_next_card()
        assert card1["front"] == "Q1"
        mode.mark_incorrect()

        card2 = mode.get_next_card()
        assert card2["front"] == "Q2"
        mode.mark_correct()

        card3 = mode.get_next_card()
        assert card3["front"] == "Q3"
        mode.mark_correct()

        back_to_q1 = mode.get_next_card()
        assert back_to_q1["front"] == "Q1"

    def test_adaptive_mode_completes_all_correct(self, sample_flashcards: list) -> None:
        """Test adaptive mode completes when all correct."""
        mode = AdaptiveMode(sample_flashcards)

        cards_answered = 0
        while not mode.is_complete():
            card = mode.get_next_card()
            assert card is not None
            mode.mark_correct()
            cards_answered += 1
            if cards_answered > 100:
                pytest.fail("Adaptive mode stuck in loop")

        assert mode.is_complete()

    def test_adaptive_mode_handles_multiple_incorrect(
        self, sample_flashcards: list
    ) -> None:
        """Test adaptive mode handles multiple incorrect answers."""
        mode = AdaptiveMode(sample_flashcards)

        _ = mode.get_next_card()
        mode.mark_incorrect()

        _ = mode.get_next_card()
        mode.mark_incorrect()

        _ = mode.get_next_card()
        mode.mark_correct()

        assert mode.get_next_card()["front"] in {"Q1", "Q2"}

    def test_adaptive_mode_removes_from_queue_when_correct(
        self, sample_flashcards: list
    ) -> None:
        """Test adaptive mode removes card from queue when answered correctly."""
        mode = AdaptiveMode(sample_flashcards)

        _ = mode.get_next_card()
        mode.mark_incorrect()

        _ = mode.get_next_card()
        mode.mark_correct()

        _ = mode.get_next_card()
        mode.mark_correct()

        back_to_q1 = mode.get_next_card()
        assert back_to_q1["front"] == "Q1"

        mode.mark_correct()

        assert mode.is_complete()

    def test_adaptive_mode_stats_tracking(self, sample_flashcards: list) -> None:
        """Test adaptive mode tracks statistics correctly."""
        mode = AdaptiveMode(sample_flashcards)

        mode.get_next_card()
        mode.mark_incorrect()

        mode.get_next_card()
        mode.mark_correct()

        stats = mode.get_stats()
        assert stats["correct"] == 1
        assert stats["incorrect"] == 1
        assert stats["total"] == 3


class TestQuizModeBase:
    """Test base QuizMode functionality."""

    def test_quiz_mode_is_abstract(self, sample_flashcards: list) -> None:
        """Test QuizMode cannot be instantiated directly."""
        with pytest.raises(TypeError):
            QuizMode(sample_flashcards)

    def test_quiz_mode_stats_independent(self, sample_flashcards: list) -> None:
        """Test different mode instances have independent stats."""
        mode1 = SequentialMode(sample_flashcards)
        mode2 = SequentialMode(sample_flashcards)

        mode1.get_next_card()
        mode1.mark_correct()

        stats1 = mode1.get_stats()
        stats2 = mode2.get_stats()

        assert stats1["correct"] == 1
        assert stats2["correct"] == 0

    def test_quiz_mode_get_stats_returns_copy(self, sample_flashcards: list) -> None:
        """Test get_stats returns a copy, not reference."""
        mode = SequentialMode(sample_flashcards)

        stats1 = mode.get_stats()
        stats1["correct"] = 999

        stats2 = mode.get_stats()
        assert stats2["correct"] == 0


class TestQuizModeSingleCard:
    """Test quiz modes with single card."""

    def test_sequential_single_card(self) -> None:
        """Test sequential mode with single card."""
        cards = [{"front": "Only", "back": "Answer"}]
        mode = SequentialMode(cards)

        card = mode.get_next_card()
        assert card["front"] == "Only"
        assert not mode.is_complete()

        mode.mark_correct()
        assert mode.is_complete()
        assert mode.get_next_card() is None

    def test_adaptive_single_card(self) -> None:
        """Test adaptive mode with single card."""
        cards = [{"front": "Only", "back": "Answer"}]
        mode = AdaptiveMode(cards)

        card = mode.get_next_card()
        assert card["front"] == "Only"

        mode.mark_incorrect()

        card_again = mode.get_next_card()
        assert card_again["front"] == "Only"

        mode.mark_correct()
        assert mode.is_complete()
