"""Rules for calculating results and question changes between quiz rounds."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TypedDict

DIFFICULTY_WEIGHTS = {"easy": 1, "medium": 2, "hard": 3}
MIN_QUESTIONS_PER_ROUND = 5
SLOW_RESPONSE_THRESHOLD_SECONDS = 10


class Question(TypedDict):
    question: str
    options: dict[str, str]
    correct_answer: str
    difficulty: str


@dataclass(frozen=True)
class QuestionResult:
    question: Question
    is_correct: bool
    elapsed_seconds: float


def average_response_time(results: Sequence[QuestionResult]) -> float:
    """Return the average response time across all answered questions."""
    return sum(result.elapsed_seconds for result in results) / len(results)


def fast_correct_questions(results: Sequence[QuestionResult]) -> list[Question]:
    """Return correctly answered questions faster than the round average."""
    average = average_response_time(results)
    return [
        result.question
        for result in results
        if result.is_correct and result.elapsed_seconds < average
    ]


def next_question_pool(
    questions: Sequence[Question], results: Sequence[QuestionResult]
) -> list[Question]:
    """Drop fast-correct questions while retaining the minimum round size."""
    next_questions = list(questions)
    for question in fast_correct_questions(results):
        if len(next_questions) <= MIN_QUESTIONS_PER_ROUND:
            break
        next_questions.remove(question)
    return next_questions


def next_round_weights(results: Sequence[QuestionResult]) -> dict[str, int]:
    """Return question-text keyed weights for the next round."""
    weights = {}
    for result in results:
        question = result.question
        base_weight = DIFFICULTY_WEIGHTS[question["difficulty"]]
        should_increase = (
            not result.is_correct
            or result.elapsed_seconds >= SLOW_RESPONSE_THRESHOLD_SECONDS
        )
        weights[question["question"]] = base_weight + (1 if should_increase else 0)
    return weights
