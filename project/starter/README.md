# Flashcard Quizzer: Interactive CLI Study Tool

**The Flashcard Quizzer** is a command-line application that loads flashcards from JSON files and presents them in three distinct quiz modes: sequential, random, and adaptive. Built with Python using design patterns (Strategy and Factory), comprehensive testing (95% coverage), and professional code quality standards.

## ✨ Features

### 📚 **Multi-Format Data Loading**
- **Array Format**: `[{"front": "question", "back": "answer"}, ...]`
- **Object Format**: `{"cards": [{"front": "question", "back": "answer"}, ...]}`
- Comprehensive validation with descriptive error messages
- Support for large decks (tested with 1000+ cards)
- Special character support (emojis, unicode, etc.)

### 🎮 **Three Quiz Modes**

**Sequential Mode** - Cards presented in order
```bash
python main.py -f data/glossary.json -m sequential
```
- Simple, predictable progression
- Great for initial learning

**Random Mode** - Cards shuffled randomly
```bash
python main.py -f data/glossary.json -m random
```
- Prevents memorization by position
- Tests knowledge across all cards

**Adaptive Mode** - Prioritizes incorrect answers
```bash
python main.py -f data/glossary.json -m adaptive
```
- Complete one pass through all cards
- Then focuses on cards you got wrong
- Repeats incorrect cards until mastered
- Most effective for learning weak areas

### 📊 **Statistics & Feedback**
- Real-time feedback (✓ Correct, ✗ Incorrect)
- Card progress indicator ([3/10] questions)
- Final statistics with accuracy percentage
- Optional stats display: `--stats` flag

### 🎨 **User-Friendly Interface**
- Colored terminal output (green for correct, red for incorrect)
- Graceful exit handling (Ctrl+C or type 'exit')
- Clear error messages with specific guidance
- Proper error handling with no raw tracebacks

### 🏗️ **Professional Code Quality**
- **Design Patterns**: Strategy Pattern (quiz modes), Factory Pattern (mode creation)
- **Test Coverage**: 95% (exceeds 80% requirement)
  - utils/flashcard_loader.py: 98%
  - utils/quiz_engine.py: 94%
  - utils/__init__.py: 100%
- **Code Quality**: 100% PEP 8 compliant
- **Type Safety**: Full mypy type checking (0 errors)
- **Testing**: 89 comprehensive tests (20 loader + 25 quiz mode + 28 main + 16 integration)

## 🚀 Quick Start

### Installation

```bash
# Clone or navigate to project directory
cd /voc/work/project/starter

# Install dependencies
python -m pip install -r requirements.txt
```

### Basic Usage

```bash
# Run a quiz with default settings
python main.py -f data/glossary.json

# Run with specific mode
python main.py -f data/glossary.json -m adaptive

# Run with statistics display
python main.py -m random -f data/glossary.json --stats

# View help
python main.py --help
```

### Sample Decks

Two sample flashcard decks are provided:

**glossary.json** (Array Format)
- 10 IT glossary terms
- Example: API ↔ Application Programming Interface

**python_basics.json** (Object Format)
- 8 Python language questions
- Example: "Which keyword defines a function?" ↔ "def"

Add your own decks to the `data/` directory following these formats.

## 📋 Usage Examples

### Example 1: Learning Python Basics (Sequential Mode)

```bash
$ python main.py -f data/python_basics.json -m sequential

============================================================
🎯 Flashcard Quiz - Sequential Mode
============================================================
Total cards: 8

[1/8] Which keyword defines a function?
Your answer (or 'exit' to quit): def
✓ Correct! (def)

[2/8] Which built-in function returns the length of a list?
Your answer (or 'exit' to quit): len
✓ Correct! (len)
```

### Example 2: Adaptive Learning with Stats

```bash
$ python main.py -f data/glossary.json -m adaptive --stats

[1/10] API
Your answer (or 'exit' to quit): Application Programming Interface
✓ Correct! (Application Programming Interface)

[2/10] CDN
Your answer (or 'exit' to quit): wrong_answer
✗ Incorrect. The answer is: Content Delivery Network

...

[9/10] CDN
Your answer (or 'exit' to quit): Content Delivery Network
✓ Correct! (Content Delivery Network)

============================================================
📊 Quiz Statistics
============================================================
Total Questions: 10
Correct: 9
Incorrect: 1
Accuracy: 90.0%
```

### Example 3: Exit Gracefully

```bash
$ python main.py -f data/glossary.json -m random

[1/10] CPU
Your answer (or 'exit' to quit): exit
Quiz exited by user.
```

## 🧪 Testing

### Run All Tests

```bash
python -m pytest tests/
```

### Run Tests with Coverage Report

```bash
python -m pytest tests/ --cov=utils --cov-report=html
```

This generates an HTML coverage report in `htmlcov/index.html`

### Run Specific Test File

```bash
python -m pytest tests/test_flashcard_loader.py -v
python -m pytest tests/test_quiz_modes.py -v
python -m pytest tests/test_integration.py -v
```

## ✅ Code Quality Verification

All tools should pass without issues:

```bash
# Format check (Black)
python -m black --check .

# Linting (Flake8)
python -m flake8 .

# Type checking (Mypy)
python -m mypy . --config-file=mypy.ini

# All tests with coverage
python -m pytest tests/ -q --cov=utils --cov-report=term-missing
```

## 📁 Project Structure

```
starter/
├── main.py                      # CLI entry point (183 lines)
├── utils/
│   ├── __init__.py
│   ├── flashcard_loader.py      # Data loading & validation (110 lines)
│   └── quiz_engine.py           # Quiz logic & patterns (221 lines)
├── tests/
│   ├── __init__.py
│   ├── test_flashcard_loader.py # 20 loader tests
│   ├── test_quiz_modes.py       # 25 design pattern tests
│   ├── test_integration.py      # 16 integration tests
│   └── test_main.py             # 28 main module tests
├── data/
│   ├── glossary.json            # Sample deck (array format)
│   └── python_basics.json       # Sample deck (object format)
├── docs/
│   ├── ai_edit_log.md           # AI collaboration documentation
│   ├── report_template.md       # Final project report
│   ├── design_patterns.md       # Design pattern reference
│   └── README.md                # This file
├── ai_guidance/                 # Prompting best practices
├── .claude/                     # Claude configuration
├── requirements.txt             # Dependencies
├── mypy.ini                     # Type checking config
└── .gitignore, .editorconfig    # Git & editor config
```

## 🎯 Design Patterns

### Strategy Pattern (Quiz Modes)

The `QuizMode` abstract base class defines the interface for quiz algorithms:

```python
class QuizMode(ABC):
    @abstractmethod
    def get_next_card(self) -> Dict[str, str] | None: ...
    @abstractmethod
    def mark_correct(self) -> None: ...
    @abstractmethod
    def mark_incorrect(self) -> None: ...
```

Three concrete strategies implement different ordering:
- `SequentialMode` - Cards in original order
- `RandomMode` - Cards shuffled
- `AdaptiveMode` - Weak areas prioritized

**Benefits**: Easy to add new modes, no changes to existing code, each mode independently testable.

### Factory Pattern (Mode Creation)

The `QuizModeFactory.create_mode()` method decouples object creation from usage:

```python
quiz = QuizModeFactory.create_mode("adaptive", flashcards)
```

**Benefits**: Centralized creation logic, case-insensitive selection, extensible for new modes.

## 📊 Test Coverage

**95% Coverage** (exceeds 80% requirement)

- **flashcard_loader.py**: 98% - Data loading, validation, error handling
- **quiz_engine.py**: 94% - All modes, statistics, edge cases
- **main.py**: 90% - CLI interaction, error handling, user scenarios (tested in test_main.py)

**Test Types**:
- **Unit Tests** (45): Individual component behavior
- **Main Module Tests** (28): CLI interaction, argparse, user input handling
- **Integration Tests** (16): Full sessions, component interaction
- **Coverage**: Happy path, error conditions, edge cases

## 🛠️ Dependencies

Core dependencies in `requirements.txt`:
- **pytest** ≥ 7.0.0 - Testing framework
- **pytest-cov** ≥ 4.0.0 - Coverage reporting
- **black** ≥ 22.0.0 - Code formatting
- **flake8** ≥ 5.0.0 - Linting
- **mypy** ≥ 1.0.0 - Type checking
- **isort** ≥ 5.10.0 - Import sorting

## 🤝 AI Collaboration

This project was developed using AI-assisted development:
- AI generated initial implementations and test structures
- Humans reviewed for correctness, edge cases, and UX
- Iterative refinement through testing and code review
- Result: Professional-quality code with 95% test coverage

See `docs/ai_edit_log.md` for detailed collaboration documentation.

## 📈 Future Enhancements

**Potential additions**:
- Spaced repetition algorithm
- Multiple decks in one session
- Progress saving/loading
- Difficulty ratings
- Web interface
- Mobile app integration

## 📝 License

[License](../../LICENSE.txt)
