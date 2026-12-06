"""A file-backed multiple-choice quiz engine for Stage 3."""

from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
import random
import time

from question_loader import QuestionDataError, load_questions
import round_rules
from round_rules import DIFFICULTY_WEIGHTS, Question, QuestionResult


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
    questions: Sequence[Question],
    results: Sequence[bool],
    weights: dict[str, int] | None = None,
) -> tuple[int, int, int]:
    """Return earned points, maximum points, and the rounded percentage."""
    question_weight = (
        (lambda question: weights[question["question"]])
        if weights is not None
        else (lambda question: DIFFICULTY_WEIGHTS[question["difficulty"]])
    )
    maximum_score = sum(
        question_weight(question) for question in questions
    )
    earned_score = sum(
        question_weight(question)
        for question, correct in zip(questions, results)
        if correct
    )
    percentage = (
        (earned_score * 200 + maximum_score) // (2 * maximum_score)
        if maximum_score
        else 0
    )
    return earned_score, maximum_score, percentage


def _ask_question(
    number: int,
    question: Question,
    input_fn: Callable[[str], str],
    output_fn: Callable[[str], None],
    clock_fn: Callable[[], float],
) -> tuple[bool, float]:
    output_fn(f"\nQuestion {number}: {question['question']}")
    for label, choice in question["options"].items():
        output_fn(f"{label}) {choice}")

    start_time = clock_fn()
    answer = input_fn("Your answer: ")
    elapsed_seconds = clock_fn() - start_time

    normalized_answer = _normalize_answer(answer)
    valid_answer = normalized_answer in {"A", "B", "C", "D"}
    correct = is_correct_answer(answer, question["correct_answer"])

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
    return correct, elapsed_seconds


def play_round(
    questions: Sequence[Question],
    weights: dict[str, int],
    input_fn: Callable[[str], str] | None = None,
    output_fn: Callable[[str], None] | None = None,
    clock_fn: Callable[[], float] | None = None,
    shuffle_fn: Callable[[list[Question]], None] | None = None,
) -> list[QuestionResult]:
    """Run a shuffled timed round and return per-question results."""
    if input_fn is None:
        input_fn = input
    if output_fn is None:
        output_fn = print
    if clock_fn is None:
        clock_fn = time.monotonic
    if shuffle_fn is None:
        shuffle_fn = random.shuffle

    round_questions = list(questions)
    shuffle_fn(round_questions)

    results = []
    for number, question in enumerate(round_questions, start=1):
        correct, elapsed_seconds = _ask_question(
            number, question, input_fn, output_fn, clock_fn
        )
        results.append(QuestionResult(question, correct, elapsed_seconds))

    score, total = calculate_score(
        result.is_correct for result in results
    )
    output_fn(f"\nYou scored {score} out of {total}.")
    earned_score, maximum_score, percentage = calculate_weighted_score(
        round_questions,
        [result.is_correct for result in results],
        weights,
    )
    output_fn(
        f"Weighted score: {earned_score} out of {maximum_score} ({percentage}%)."
    )
    return results


def play_game(
    questions: Sequence[Question],
    input_fn: Callable[[str], str] | None = None,
    output_fn: Callable[[str], None] | None = None,
    clock_fn: Callable[[], float] | None = None,
    shuffle_fn: Callable[[list[Question]], None] | None = None,
) -> list[list[QuestionResult]]:
    """Run adaptive quiz rounds until the player declines to continue."""
    if input_fn is None:
        input_fn = input
    if output_fn is None:
        output_fn = print

    question_pool = list(questions)
    weights = {
        question["question"]: DIFFICULTY_WEIGHTS[question["difficulty"]]
        for question in question_pool
    }
    all_results = []
    round_number = 1

    output_fn("Welcome to the quiz!")
    while True:
        output_fn(f"Round {round_number}")
        results = play_round(
            question_pool,
            weights,
            input_fn,
            output_fn,
            clock_fn,
            shuffle_fn,
        )
        all_results.append(results)

        replay_answer = input_fn("Play again? (y/n): ")
        if replay_answer.strip().lower() not in {"y", "yes"}:
            output_fn("Thanks for playing!")
            return all_results

        question_pool = round_rules.next_question_pool(question_pool, results)
        weights = round_rules.next_round_weights(results)
        round_number += 1


def run_quiz_from_file(
    file_path: str | Path,
    input_fn: Callable[[str], str] | None = None,
    output_fn: Callable[[str], None] | None = None,
    clock_fn: Callable[[], float] | None = None,
    shuffle_fn: Callable[[list[Question]], None] | None = None,
) -> list[list[QuestionResult]]:
    """Load questions from a file and start the game."""
    questions = load_questions(file_path)
    return play_game(
        questions,
        input_fn=input_fn,
        output_fn=output_fn,
        clock_fn=clock_fn,
        shuffle_fn=shuffle_fn,
    )


if __name__ == "__main__":
    try:
        run_quiz_from_file(Path(__file__).with_name("quiz_questions.json"))
    except QuestionDataError as error:
        raise SystemExit(f"Could not start quiz: {error}") from None
