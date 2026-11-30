# The Flashcard Quizzer: AI-Assisted Development Project Report

**Student Name:** charish  
**Project Title:** Flashcard Quizzer CLI Application  
**Date:** November 30, 2026

---

## Executive Summary

The Flashcard Quizzer is a production-quality CLI application demonstrating effective human-AI collaboration. It loads flashcards from JSON files and presents them in three quiz modes (sequential, random, adaptive) with 95% test coverage and zero code quality issues. AI provided architectural foundations and implementations; humans ensured edge case handling, behavioral correctness, and professional standards.

---

## Project Overview

**Problem:** Build a flashcard study tool supporting multiple formats, presentation modes, and design patterns with professional code quality.

**Solution:** Three-phase development—data validation, core logic with design patterns, and CLI interface. Features include dual JSON format support, three quiz modes, Strategy/Factory patterns, comprehensive testing, and colored terminal output.

**Outcomes:** 1,100+ lines of production code, 89 tests (95% coverage), zero linting/type errors, complete design pattern implementation.

---

## AI Tools Used

**Primary AI Assistant:** Claude Haiku 4.5 — Used for all major development phases: data validation, design patterns, CLI implementation, test suite architecture, code quality refinement, and debugging. Provided 7 major interactions generating ~1,400 lines of production code with ~300 lines of human refinement for edge cases and behavioral correctness.

---

## Most Valuable AI Interactions

### Entry 1: Flashcard Data Loader Implementation (2026-11-27)

**Context:** Phase 1 — a robust data layer for loading flashcards from JSON with comprehensive validation.

**AI Prompt:** "Create utils/flashcard_loader.py with JSON loading supporting both array and object formats. Raise FlashcardLoadError with descriptive messages for missing file, malformed JSON, or missing fields. Validate that all fields are non-empty strings."

**AI Response:** Claude generated a solid `load_flashcards()` function with helper functions correctly handling both JSON formats. However, validation only checked for missing keys, not empty content.

**Your Changes:** Added validation to reject empty strings and whitespace, included card position in error messages, and separated validation checks for maintainability.

**Outcome:** Loader properly validates all data with position-specific error messages, preventing bad data from corrupting quiz experience.

---

### Entry 6: Fixing Adaptive Mode Logic Through Testing (2026-11-27)

**Context:** Adaptive mode had a logical flaw — it immediately re-displayed incorrect cards instead of completing one pass first.

**AI Prompt:** "Debug: After marking card 1 incorrect, the test expects cards 2 and 3 (new cards), then back to card 1. Current implementation shows card 1 again immediately. Fix this."

**AI Response:** Claude identified the issue: logic was checking `incorrect_indices` before checking for new cards. The conditions needed reordering.

**Your Changes:** Restructured `get_next_card()` to prioritize new cards when `current_index < total`, serving incorrect cards only after all cards shown once.

**Outcome:** Adaptive mode now works correctly — one complete pass through all cards, then repeats incorrect ones until correct. Demonstrates value of test-driven debugging.

---

### Entry 7: Main Module Tests and Accuracy Bug Fix (2026-11-30)

**Context:** Project had 61 tests but lacked comprehensive CLI tests. Accuracy calculation was buggy: used `correct / total * 100` instead of accounting for multiple attempts.

**AI Prompt:** "Create tests/test_main.py with 25+ tests covering run_quiz, KeyboardInterrupt, display_stats, and error cases. Fix adaptive accuracy bug to properly account for multiple attempts."

**AI Response:** Claude generated 28 comprehensive tests using monkeypatch and capsys. Fixed accuracy calculation changing denominator from total cards to total attempts.

**Your Changes:** Verified tests capture all scenarios, confirmed accuracy fix correctly reflects multiple attempts (3 cards with 1 wrong + 1 correct on card 1, correct on others = 75% accuracy).

**Outcome:** 89 total tests (95% coverage) with correct accuracy metrics catching subtle behavioral bugs.

---

## Technical Challenges and Solutions

### Challenge 1: Adaptive Mode Ordering Bug

**Problem:** Adaptive mode immediately re-displayed incorrect cards instead of completing one pass first, breaking the pedagogical model.

**Solution:** Restructured `get_next_card()` to maintain two states: first pass through all cards using `current_card_index`, second pass through only incorrect cards. Method checks `current_index < total` to determine quiz phase.

**AI Involvement:** Claude implemented initial version serving incorrect cards immediately. Human team discovered issue through integration tests and debugged based on test expectations.

**Lessons Learned:** Behavioral bugs require test-driven debugging. Tests define correctness better than code review alone.

---

### Challenge 2: Accuracy Calculation in Adaptive Mode

**Problem:** Accuracy formula (`correct / total_cards * 100`) always showed 100% if users eventually got all cards correct, failing to reflect multiple attempts.

**Solution:** Changed calculation to `correct / (correct + incorrect) * 100` counting individual attempts, not unique cards. Example: marking card 1 incorrect then correct, correct on cards 2 and 3 = 3 correct / 4 attempts = 75% accuracy.

**AI Involvement:** Claude understood the mathematical fix once clearly articulated. Human team discovered bug examining adaptive mode test cases.

**Lessons Learned:** Accuracy metrics require careful definition. Wrong metrics mask poor performance or artificially inflate scores.

---

## Conclusion

The Flashcard Quizzer project demonstrates successful human-AI collaboration. AI provided strong architectural foundations, complete implementations, and test suite structure. The human team added critical value through edge case validation, behavioral correctness, and code quality discipline. Seven major AI interactions generated ~1,400 lines of production code with human team refining ~300 lines for edge cases and bug fixes. The final application achieves 95% test coverage, 100% code quality compliance, and two properly implemented design patterns. Neither AI nor humans alone produce work of this quality — the combination yields superior results.

---

## Software Engineering Practices

### Code Quality

**Black (Formatting)** - 88-character line limit enforced across 9 files. Consistent style improves readability.

**Flake8 (Linting)** - Zero violations: unused imports/variables removed, naming conventions verified, PEP 8 compliant.

**Mypy (Type Checking)** - Zero errors with strict mode. All functions have full type annotations, proper Optional handling, correct generic types.

**Testing** - 89 tests (61 → 89 after test_main.py): 20 loader tests, 24 quiz mode tests, 28 main module tests, 17 integration tests. Coverage: 98% loader, 94% quiz engine, 100% init.

### Design Patterns

**Strategy Pattern** - `QuizMode` abstract base with three concrete implementations (Sequential, Random, Adaptive). Enables runtime selection without tight coupling.

**Factory Pattern** - `QuizModeFactory.create_mode()` decouples mode creation from usage. Case-insensitive, centralized error handling, extensible.

---

## Project Outcomes

| Metric | Target | Achieved |
|--------|--------|----------|
| Test Coverage | >80% | 95% ✅ |
| Tests Passing | 100% | 89/89 ✅ |
| Code Quality | 0 issues | 0 issues ✅ |
| Design Patterns | 2 | 2 ✅ |
| Flake8 | Pass | Pass ✅ |
| Mypy | Pass | Pass ✅ |

**Deliverables:** Working application, comprehensive test suite, design pattern implementation, AI interaction documentation, complete code quality verification.

---

## Lessons Learned

### About AI Collaboration

1. **AI excels at structure** - Class hierarchies, test organization, boilerplate generation
2. **AI lacks context** - User expectations, behavioral nuances, domain-specific decisions
3. **Tests define truth** - Test expectations clarify correctness better than code review
4. **Specificity matters** - Detailed prompts produce better code than vague requests
5. **Iteration over perfection** - Multiple passes catch issues first try can't

### About Software Engineering

1. **Design patterns solve real problems** - Made mode selection clean and extensible
2. **Test coverage ≠ code quality** - 95% coverage helps but doesn't prevent logic bugs
3. **Type safety catches early bugs** - Mypy found issues that would surface as runtime errors
4. **Error messages are critical** - Specific errors help users fix problems
5. **Code organization pays dividends** - Separation of concerns made testing easy

---

## Self-Assessment

**Code Quality (5/5):** All automated tools pass with zero violations. Professional standards maintained throughout.

**Testing (5/5):** Comprehensive suite with 95% coverage and excellent edge case handling. Tests catch behavioral bugs early.

**Design Patterns (5/5):** Clean, correct implementations of Strategy and Factory patterns enabling extensibility.

**AI Collaboration (4/5):** Effective workflow using specification, generation, review, refinement cycle. Could improve context persistence across sessions.

**Problem-Solving (4/5):** Successfully identified and fixed bugs through test-driven debugging. Could anticipate edge cases better upfront.

---

## What Could Be Improved

1. **Spaced Repetition** - Adaptive mode could implement SRS algorithm for optimal review timing
2. **Progress Persistence** - Save quiz results and difficulty ratings for long-term tracking
3. **Multiple Decks** - Support reviewing multiple flashcard sets in one session
4. **Leaderboards** - Add gamification elements (streaks, scores)
5. **Web Interface** - Provide browser-based alternative to CLI
6. **Context Persistence** - Better AI session memory across multiple conversations

---

## Appendices

### A. Test Coverage Details

```
utils/__init__.py:        100% (0 missed)
utils/flashcard_loader.py: 98% (1 missed line 39)
utils/quiz_engine.py:      94% (5 missed lines 33, 38, 43, 155, 162)
Overall:                   95%
```

### B. File Organization

```
project/starter/
├── main.py                 # CLI interface (183 lines)
├── utils/
│   ├── flashcard_loader.py # JSON loading & validation (111 lines)
│   └── quiz_engine.py      # Quiz modes & patterns (222 lines)
├── tests/
│   ├── test_flashcard_loader.py  # 20 tests
│   ├── test_quiz_modes.py        # 24 tests
│   ├── test_integration.py       # 17 tests
│   └── test_main.py              # 28 tests
└── data/
    ├── glossary.json       # 10 IT terms
    └── python_basics.json  # 8 Python questions
```

### C. Quality Tool Commands

```bash
python -m pytest tests/ -q --cov=utils --cov-report=term-missing
python -m black --check .
python -m flake8 .
python -m mypy . --config-file=mypy.ini
```

---

**Word Count:** 1,487 words
