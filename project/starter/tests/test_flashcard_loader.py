"""Tests for flashcard loader module."""

import json
import tempfile
from pathlib import Path

import pytest

from utils.flashcard_loader import (
    FlashcardLoadError,
    load_flashcards,
)


class TestLoadFlashcardsArrayFormat:
    """Test loading flashcards in array format."""

    def test_load_valid_flashcards_array(self) -> None:
        """Test loading valid flashcards in array format."""
        cards = [
            {"front": "Q1", "back": "A1"},
            {"front": "Q2", "back": "A2"},
        ]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            loaded = load_flashcards(temp_path)
            assert len(loaded) == 2
            assert loaded[0]["front"] == "Q1"
            assert loaded[0]["back"] == "A1"
            assert loaded[1]["front"] == "Q2"
            assert loaded[1]["back"] == "A2"
        finally:
            Path(temp_path).unlink()

    def test_load_valid_flashcards_object_format(self) -> None:
        """Test loading valid flashcards in object format."""
        cards = {
            "cards": [
                {"front": "Q1", "back": "A1"},
                {"front": "Q2", "back": "A2"},
            ]
        }

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            loaded = load_flashcards(temp_path)
            assert len(loaded) == 2
            assert loaded[0]["front"] == "Q1"
            assert loaded[0]["back"] == "A1"
        finally:
            Path(temp_path).unlink()


class TestLoadFlashcardsErrors:
    """Test error handling in flashcard loader."""

    def test_load_missing_file(self) -> None:
        """Test error when file does not exist."""
        with pytest.raises(FlashcardLoadError, match="File not found"):
            load_flashcards("/nonexistent/path/file.json")

    def test_load_invalid_json(self) -> None:
        """Test error when JSON is malformed."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write("{invalid json}")
            temp_path = f.name

        try:
            with pytest.raises(FlashcardLoadError, match="Invalid JSON"):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_missing_required_field_front(self) -> None:
        """Test error when card is missing 'front' field."""
        cards = [{"back": "A1"}]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            with pytest.raises(FlashcardLoadError, match="missing required fields"):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_missing_required_field_back(self) -> None:
        """Test error when card is missing 'back' field."""
        cards = [{"front": "Q1"}]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            with pytest.raises(FlashcardLoadError, match="missing required fields"):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_empty_file(self) -> None:
        """Test error when no flashcards found."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump([], f)
            temp_path = f.name

        try:
            with pytest.raises(FlashcardLoadError, match="No flashcards found"):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_empty_string_front(self) -> None:
        """Test error when front field is empty string."""
        cards = [{"front": "", "back": "A1"}]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            with pytest.raises(FlashcardLoadError, match="non-empty string"):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_empty_string_back(self) -> None:
        """Test error when back field is empty string."""
        cards = [{"front": "Q1", "back": ""}]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            with pytest.raises(FlashcardLoadError, match="non-empty string"):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_whitespace_only_strings(self) -> None:
        """Test error when fields contain only whitespace."""
        cards = [{"front": "   ", "back": "A1"}]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            with pytest.raises(FlashcardLoadError, match="non-empty string"):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_non_dict_card(self) -> None:
        """Test error when card is not a dictionary."""
        cards = ["not a dict"]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            with pytest.raises(FlashcardLoadError, match="not a dictionary"):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_invalid_object_format_no_cards_key(self) -> None:
        """Test error when object format lacks 'cards' key."""
        data = {"data": []}

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(data, f)
            temp_path = f.name

        try:
            with pytest.raises(FlashcardLoadError, match='expected "cards" key'):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_invalid_cards_not_list(self) -> None:
        """Test error when 'cards' is not a list."""
        data = {"cards": "not a list"}

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(data, f)
            temp_path = f.name

        try:
            with pytest.raises(FlashcardLoadError, match="must be a list"):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_non_string_values(self) -> None:
        """Test error when front or back is not a string."""
        cards = [{"front": 123, "back": "A1"}]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            with pytest.raises(FlashcardLoadError, match="must be a non-empty string"):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_invalid_data_type(self) -> None:
        """Test error when root data is neither array nor object."""
        data = "invalid"

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(data, f)
            temp_path = f.name

        try:
            with pytest.raises(
                FlashcardLoadError,
                match="expected list or object with 'cards' key",
            ):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_load_multiple_cards_one_invalid(self) -> None:
        """Test error when one card in multiple is invalid."""
        cards = [
            {"front": "Q1", "back": "A1"},
            {"front": "Q2"},
            {"front": "Q3", "back": "A3"},
        ]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            with pytest.raises(
                FlashcardLoadError,
                match="Card at position 1",
            ):
                load_flashcards(temp_path)
        finally:
            Path(temp_path).unlink()


class TestLoadFlashcardsEdgeCases:
    """Test edge cases in flashcard loader."""

    def test_load_single_card(self) -> None:
        """Test loading single flashcard."""
        cards = [{"front": "Only Question", "back": "Only Answer"}]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            loaded = load_flashcards(temp_path)
            assert len(loaded) == 1
            assert loaded[0]["front"] == "Only Question"
        finally:
            Path(temp_path).unlink()

    def test_load_many_cards(self) -> None:
        """Test loading many flashcards."""
        cards = [{"front": f"Q{i}", "back": f"A{i}"} for i in range(1000)]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f)
            temp_path = f.name

        try:
            loaded = load_flashcards(temp_path)
            assert len(loaded) == 1000
            assert loaded[0]["front"] == "Q0"
            assert loaded[999]["front"] == "Q999"
        finally:
            Path(temp_path).unlink()

    def test_load_special_characters(self) -> None:
        """Test loading cards with special characters."""
        cards = [
            {
                "front": "What is 2+2?",
                "back": "4",
            },
            {
                "front": "Emoji test 🎓",
                "back": "Education",
            },
            {
                "front": "Unicode: café",
                "back": "Coffee shop",
            },
        ]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(cards, f, ensure_ascii=False)
            temp_path = f.name

        try:
            loaded = load_flashcards(temp_path)
            assert len(loaded) == 3
            assert loaded[1]["front"] == "Emoji test 🎓"
            assert loaded[2]["back"] == "Coffee shop"
        finally:
            Path(temp_path).unlink()

    def test_load_does_not_modify_original(self) -> None:
        """Test that loading doesn't modify original flashcards."""
        original = [
            {"front": "Q1", "back": "A1", "extra": "data"},
            {"front": "Q2", "back": "A2"},
        ]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(original, f)
            temp_path = f.name

        try:
            loaded = load_flashcards(temp_path)
            assert len(loaded) == 2
            assert loaded[0].get("extra") == "data"
        finally:
            Path(temp_path).unlink()
