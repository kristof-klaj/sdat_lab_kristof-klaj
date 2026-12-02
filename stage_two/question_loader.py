import json
from pathlib import Path


class QuestionDataError(Exception):
    """Raised when question data cannot be read or is invalid."""


def load_questions(file_path):
    """Load and validate questions from a JSON file."""
    try:
        with Path(file_path).open(encoding="utf-8") as questions_file:
            data = json.load(questions_file)
    except (OSError, UnicodeError) as error:
        raise QuestionDataError(f"Could not read questions file: {error}") from error
    except json.JSONDecodeError as error:
        raise QuestionDataError(f"Invalid JSON in questions file: {error}") from error

    if not isinstance(data, dict) or not isinstance(data.get("questions"), list):
        raise QuestionDataError(
            "The 'questions' field must be a list of question objects."
        )

    questions = data["questions"]
    if len(questions) < 5:
        raise QuestionDataError(
            f"The 'questions' field must contain at least five questions; "
            f"found {len(questions)}."
        )

    for number, question in enumerate(questions, start=1):
        if not isinstance(question, dict):
            raise QuestionDataError(
                f"Question {number}, field 'question': expected a question object."
            )

        for field in ("question", "options", "correct_answer", "difficulty"):
            if field not in question:
                raise QuestionDataError(
                    f"Question {number}, field '{field}' is required."
                )

        text = question["question"]
        if not isinstance(text, str) or not text.strip():
            raise QuestionDataError(
                f"Question {number}, field 'question' must be non-empty text."
            )

        options = question["options"]
        if not isinstance(options, dict) or set(options) != {"A", "B", "C", "D"}:
            raise QuestionDataError(
                f"Question {number}, field 'options' must contain exactly "
                "the labels A, B, C, and D."
            )

        for label, option_text in options.items():
            if not isinstance(option_text, str) or not option_text.strip():
                raise QuestionDataError(
                    f"Question {number}, field 'options[{label!r}]' "
                    "must be non-empty text."
                )

        correct_answer = question["correct_answer"]
        if not isinstance(correct_answer, str) or correct_answer not in options:
            raise QuestionDataError(
                f"Question {number}, field 'correct_answer' must be one "
                "of A, B, C, or D."
            )

        difficulty = question["difficulty"]
        if not isinstance(difficulty, str) or difficulty not in {
            "easy",
            "medium",
            "hard",
        }:
            raise QuestionDataError(
                f"Question {number}, field 'difficulty' must be easy, "
                "medium, or hard."
            )

    return questions
