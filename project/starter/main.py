"""Flashcard Quizzer - Command-line flashcard quiz application."""

import argparse
import sys

from utils.flashcard_loader import FlashcardLoadError, load_flashcards
from utils.quiz_engine import QuizModeFactory


class Colors:
    """ANSI color codes for terminal output."""

    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    RESET = "\033[0m"
    BOLD = "\033[1m"


def print_colored(text: str, color: str) -> None:
    """Print colored text to terminal.

    Args:
        text: Text to print
        color: Color code from Colors class
    """
    print(f"{color}{text}{Colors.RESET}")


def print_header(text: str) -> None:
    """Print a header line.

    Args:
        text: Header text
    """
    print_colored(f"\n{'='*60}\n{text}\n{'='*60}", Colors.BOLD)


def run_quiz(mode_name: str, flashcards: list) -> dict:
    """Run a quiz session.

    Args:
        mode_name: Name of the quiz mode
        flashcards: List of flashcard dictionaries

    Returns:
        Final statistics dictionary
    """
    quiz = QuizModeFactory.create_mode(mode_name, flashcards)

    print_header(f"🎯 Flashcard Quiz - {mode_name.capitalize()} Mode")
    print(f"Total cards: {quiz.stats['total']}\n")

    card_number = 0

    try:
        while not quiz.is_complete():
            card = quiz.get_next_card()
            if not card:
                break

            card_number += 1
            print(
                f"\n[{card_number}/{quiz.stats['total']}] "
                f"{Colors.BLUE}{card['front']}{Colors.RESET}"
            )

            user_input = input("Your answer (or 'exit' to quit): ").strip()

            if user_input.lower() == "exit":
                print_colored("\nQuiz exited by user.", Colors.YELLOW)
                return quiz.get_stats()

            if user_input.lower() == card["back"].lower():
                print_colored(f"✓ Correct! ({card['back']})", Colors.GREEN)
                quiz.mark_correct()
            else:
                print_colored(
                    f"✗ Incorrect. The answer is: {card['back']}",
                    Colors.RED,
                )
                quiz.mark_incorrect()

    except KeyboardInterrupt:
        print_colored("\n\nQuiz interrupted.", Colors.YELLOW)
        return quiz.get_stats()

    print_colored("\n🎉 Quiz Complete!", Colors.GREEN)
    return quiz.get_stats()


def display_stats(stats: dict) -> None:
    """Display quiz statistics.

    Args:
        stats: Statistics dictionary from quiz
    """
    print_header("📊 Quiz Statistics")

    total = stats["total"]
    correct = stats["correct"]
    incorrect = stats["incorrect"]
    attempts = correct + incorrect
    percentage = (correct / attempts * 100) if attempts > 0 else 0

    print(f"Total Questions: {total}")
    print(f"Correct: {correct}")
    print(f"Incorrect: {incorrect}")
    print(f"Accuracy: {percentage:.1f}%\n")


def main() -> int:
    """Main entry point for the Flashcard Quizzer.

    Returns:
        Exit code (0 for success, 1 for error)
    """
    parser = argparse.ArgumentParser(
        description="Flashcard Quizzer - Quiz yourself on flashcards",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python main.py -f data/glossary.json\n"
            "  python main.py --file data/python_basics.json --mode adaptive\n"
            "  python main.py -m random -f data/glossary.json --stats"
        ),
    )

    parser.add_argument(
        "-f",
        "--file",
        required=True,
        help="Path to the JSON flashcard file",
    )

    parser.add_argument(
        "-m",
        "--mode",
        default="sequential",
        choices=QuizModeFactory.get_supported_modes(),
        help="Quiz mode (default: sequential)",
    )

    parser.add_argument(
        "--stats",
        action="store_true",
        help="Display statistics after quiz",
    )

    try:
        args = parser.parse_args()
    except SystemExit:
        return 1

    file_path = args.file

    try:
        flashcards = load_flashcards(file_path)
    except FlashcardLoadError as e:
        print_colored(f"Error: {str(e)}", Colors.RED)
        return 1
    except Exception as e:
        print_colored(
            f"Unexpected error loading flashcards: {str(e)}",
            Colors.RED,
        )
        return 1

    try:
        stats = run_quiz(args.mode, flashcards)
    except Exception as e:
        print_colored(f"Error during quiz: {str(e)}", Colors.RED)
        return 1

    if args.stats:
        display_stats(stats)

    return 0


if __name__ == "__main__":
    sys.exit(main())
