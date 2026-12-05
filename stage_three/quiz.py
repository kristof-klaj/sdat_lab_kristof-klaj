"""A file-backed multiple-choice quiz for Stage 2."""

from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
from typing import TypedDict

from question_loader import QuestionDataError, load_questions

DIFFICULTY_WEIGHTS = {"easy": 1, "medium": 2, "hard": 3}


class Question(TypedDict):
    question: str
    options: dict[str, str]
    correct_answer: str
    difficulty: str


def _normalize_answer(answer: str) -> str:
    return answer.strip().upper()


def is_correct_answer(answer: str, correct_answer: str) -> bool:
    """Return whether an A-D answer matches, ignoring case and outer spaces."""
    return _normalize_answer(answer) == correct_answer


def calculate_score(results: Iterable[bool]) -> tuple[int, int]:
    """Return the number of correct answers and the number of questions."""
    results = tuple(results)
    return sum(results), len(results)


def calculate_weighted_score(
    questions: Sequence[dict[str, str]], results: Sequence[bool]
) -> tuple[int, int, int]:
    """Return earned points, maximum points, and the rounded percentage."""
    maximum_score = sum(
        DIFFICULTY_WEIGHTS[question["difficulty"]] for question in questions
    )
    earned_score = sum(
        DIFFICULTY_WEIGHTS[question["difficulty"]]
        for question, correct in zip(questions, results)
        if correct
    )
    percentage = (
        (earned_score * 200 + maximum_score) // (2 * maximum_score)
        if maximum_score
        else 0
    )
    return earned_score, maximum_score, percentage


def play_quiz(
    questions: Sequence[Question],
    input_fn: Callable[[str], str] | None = None,
    output_fn: Callable[[str], None] | None = None,
) -> tuple[int, int]:
    """Run one quiz round and return the correct and total question counts."""
    if input_fn is None:
        input_fn = input
    if output_fn is None:
        output_fn = print

    output_fn("Welcome to the quiz!")
    results = []

    for number, question in enumerate(questions, start=1):
        output_fn(f"\nQuestion {number}: {question['question']}")
        for label, choice in question["options"].items():
            output_fn(f"{label}) {choice}")

        answer = input_fn("Your answer: ")
        normalized_answer = _normalize_answer(answer)
        valid_answer = normalized_answer in {"A", "B", "C", "D"}
        correct = is_correct_answer(answer, question["correct_answer"])
        results.append(correct)

        if correct:
            output_fn("Correct!")
        else:
            correct_label = question["correct_answer"]
            correct_choice = question["options"][correct_label]
            correct_answer_text = (
                f"The correct answer is {correct_label}) {correct_choice}."
            )
            if valid_answer:
                output_fn(f"Not quite. {correct_answer_text}")
            else:
                output_fn(f"Invalid character. {correct_answer_text}")

    score, total = calculate_score(results)
    output_fn(f"\nYou scored {score} out of {total}.")
    earned_score, maximum_score, percentage = calculate_weighted_score(
        questions, results
    )
    output_fn(
        f"Weighted score: {earned_score} out of {maximum_score} ({percentage}%)."
    )
    return score, total


def run_quiz_from_file(
    file_path: str | Path,
    input_fn: Callable[[str], str] | None = None,
    output_fn: Callable[[str], None] | None = None,
) -> tuple[int, int]:
    """Load questions from a file and run the quiz."""
    questions = load_questions(file_path)
    return play_quiz(questions, input_fn=input_fn, output_fn=output_fn)


if __name__ == "__main__":
    try:
        run_quiz_from_file(Path(__file__).with_name("quiz_questions.json"))
    except QuestionDataError as error:
        raise SystemExit(f"Could not start quiz: {error}") from None
