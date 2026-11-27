"""Flashcard data loader with validation."""

import json
from pathlib import Path
from typing import List, Dict, Any


class FlashcardLoadError(Exception):
    """Custom exception for flashcard loading errors."""

    pass


def load_flashcards(file_path: str) -> List[Dict[str, str]]:
    """Load flashcards from a JSON file.

    Supports two formats:
    - Array format: [{"front": "...", "back": "..."}]
    - Object format: {"cards": [{"front": "...", "back": "..."}]}

    Args:
        file_path: Path to the JSON file

    Returns:
        List of flashcard dictionaries with "front" and "back" keys

    Raises:
        FlashcardLoadError: If file is missing, JSON is malformed,
            or cards lack required fields
    """
    try:
        path = Path(file_path)
        if not path.exists():
            raise FlashcardLoadError(f"File not found: {file_path}")

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError as e:
        raise FlashcardLoadError(f"File not found: {file_path}") from e
    except json.JSONDecodeError as e:
        raise FlashcardLoadError(f"Invalid JSON in {file_path}: {str(e)}") from e

    cards = _extract_cards(data)
    _validate_cards(cards)

    return cards


def _extract_cards(data: Any) -> List[Dict[str, Any]]:
    """Extract cards from data, supporting both array and object formats.

    Args:
        data: Parsed JSON data

    Returns:
        List of card dictionaries

    Raises:
        FlashcardLoadError: If data format is invalid
    """
    if isinstance(data, list):
        return data
    elif isinstance(data, dict):
        if "cards" not in data:
            raise FlashcardLoadError(
                'Invalid format: expected "cards" key in object format'
            )
        if not isinstance(data["cards"], list):
            raise FlashcardLoadError('Invalid format: "cards" must be a list')
        return data["cards"]
    else:
        raise FlashcardLoadError(
            "Invalid format: expected list or object with 'cards' key"
        )


def _validate_cards(cards: List[Dict[str, Any]]) -> None:
    """Validate that all cards have required fields.

    Args:
        cards: List of card dictionaries

    Raises:
        FlashcardLoadError: If any card is invalid
    """
    if not cards:
        raise FlashcardLoadError("No flashcards found in file")

    for idx, card in enumerate(cards):
        if not isinstance(card, dict):
            raise FlashcardLoadError(f"Card at position {idx} is not a dictionary")

        if "front" not in card or "back" not in card:
            raise FlashcardLoadError(
                f"Card at position {idx} missing required fields "
                '("front" and "back")'
            )

        front = card["front"]
        back = card["back"]

        if not isinstance(front, str) or not front.strip():
            raise FlashcardLoadError(
                f"Card at position {idx}: 'front' must be a non-empty string"
            )

        if not isinstance(back, str) or not back.strip():
            raise FlashcardLoadError(
                f"Card at position {idx}: 'back' must be a non-empty string"
            )
