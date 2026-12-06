import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

import quiz
import round_rules


def _make_sample_question(number, correct_answer, difficulty):
    return {
        "question": f"Question {number}?",
        "options": {
            label: f"Option {label} for question {number}" for label in "ABCD"
        },
        "correct_answer": correct_answer,
        "difficulty": difficulty,
    }


SAMPLE_QUESTIONS = [
    _make_sample_question(1, "B", "easy"),
    _make_sample_question(2, "C", "medium"),
    _make_sample_question(3, "D", "hard"),
    _make_sample_question(4, "A", "easy"),
    _make_sample_question(5, "B", "medium"),
]


class TestAnswerValidation(unittest.TestCase):
    def test_correct_answer_ignores_case_and_surrounding_spaces(self):
        for correct_answer in "ABCD":
            for letter in (correct_answer, correct_answer.lower()):
                for answer in (
                    letter,
                    f" {letter}",
                    f"{letter} ",
                    f" {letter} ",
                    f"\t{letter}",
                    f"{letter}\t",
                    f"\t{letter}\t",
                ):
                    with self.subTest(answer=answer, correct_answer=correct_answer):
                        self.assertTrue(
                            quiz.is_correct_answer(answer, correct_answer)
                        )

    def test_empty_or_invalid_answer_is_incorrect(self):
        for answer in (
            "",
            " ",
            "\t",
            "\n",
            "E",
            "e",
            " E ",
            "1",
            "!",
            "@",
            "B.",
            "B)",
            "AB",
        ):
            with self.subTest(answer=answer):
                self.assertFalse(quiz.is_correct_answer(answer, "B"))

    def test_other_valid_answer_is_incorrect(self):
        for answer in (
            "A",
            "a",
            " A",
            "A ",
            " A ",
            "C",
            "c",
            " C",
            "C ",
            " C ",
            "D",
            "d",
            " D",
            "D ",
            " D ",
        ):
            with self.subTest(answer=answer):
                self.assertFalse(quiz.is_correct_answer(answer, "B"))


class TestScoreCalculation(unittest.TestCase):
    def test_calculate_score_returns_correct_and_total_counts(self):
        self.assertEqual(
            quiz.calculate_score([True, False, True, False, True]), (3, 5)
        )

    def test_calculate_score_handles_no_questions(self):
        self.assertEqual(quiz.calculate_score([]), (0, 0))


class TestCalculateWeightedScore(unittest.TestCase):
    def _question(self, difficulty):
        return {"difficulty": difficulty}

    def test_correct_answers_earn_each_difficulty_weight(self):
        questions = [
            self._question("easy"),
            self._question("medium"),
            self._question("hard"),
        ]

        result = quiz.calculate_weighted_score(questions, [True, True, True])

        self.assertEqual(result, (6, 6, 100))

    def test_incorrect_answers_earn_no_points(self):
        questions = [
            self._question("easy"),
            self._question("medium"),
            self._question("hard"),
        ]

        result = quiz.calculate_weighted_score(questions, [False, False, False])

        self.assertEqual(result, (0, 6, 0))

    def test_maximum_score_is_independent_of_answers(self):
        questions = [
            self._question("easy"),
            self._question("medium"),
            self._question("hard"),
        ]

        result = quiz.calculate_weighted_score(questions, [True, False, False])

        self.assertEqual(result, (1, 6, 17))

    def test_example_score_is_seven_out_of_ten_or_seventy_percent(self):
        questions = [
            self._question("hard"),
            self._question("hard"),
            self._question("medium"),
            self._question("medium"),
        ]

        result = quiz.calculate_weighted_score(
            questions, [True, False, True, True]
        )

        self.assertEqual(result, (7, 10, 70))

    def test_half_percentage_rounds_up(self):
        questions = [
            self._question("easy"),
            self._question("easy"),
            self._question("hard"),
            self._question("hard"),
        ]

        result = quiz.calculate_weighted_score(
            questions, [True, False, False, False]
        )

        self.assertEqual(result, (1, 8, 13))


class TestPlayQuiz(unittest.TestCase):
    def _play_quiz_with_answers(self, answer_values):
        events = []
        answer_iterator = iter(answer_values)

        def provide_answer(prompt):
            events.append(("input", prompt))
            return next(answer_iterator)

        answers = Mock(side_effect=provide_answer)
        result = quiz.play_quiz(
            questions=SAMPLE_QUESTIONS,
            input_fn=answers,
            output_fn=lambda text: events.append(("output", text)),
        )
        return result, events, answers

    def test_play_quiz_presents_every_question_once_in_order_with_feedback_after_each_answer(self):
        answer_values = [" b ", "X", "", "A", " b "]
        expected_reactions = ["correct", "invalid", "invalid", "correct", "correct"]
        result, events, answers = self._play_quiz_with_answers(answer_values)

        expected_events = [("output", "Welcome to the quiz!")]
        for number, (question, reaction) in enumerate(
            zip(SAMPLE_QUESTIONS, expected_reactions), start=1
        ):
            expected_events.append(
                ("output", f"\nQuestion {number}: {question['question']}")
            )
            expected_events.extend(
                ("output", f"{label}) {choice}")
                for label, choice in question["options"].items()
            )
            expected_events.append(("input", "Your answer: "))
            if reaction == "correct":
                expected_events.append(("output", "Correct!"))
            elif reaction == "invalid":
                label = question["correct_answer"]
                choice = question["options"][label]
                expected_events.append(
                    (
                        "output",
                        f"Invalid character. The correct answer is "
                        f"{label}) {choice}.",
                    )
                )
            else:
                label = question["correct_answer"]
                choice = question["options"][label]
                expected_events.append(
                    (
                        "output",
                        f"Not quite. The correct answer is {label}) {choice}.",
                    )
                )
        expected_events.extend(
            [
                ("output", "\nYou scored 3 out of 5."),
                ("output", "Weighted score: 4 out of 9 (44%)."),
            ]
        )

        self.assertEqual(result, (3, 5))
        self.assertEqual(events, expected_events)
        self.assertEqual(answers.call_count, len(SAMPLE_QUESTIONS))
        self.assertEqual(
            [call.args[0] for call in answers.call_args_list],
            ["Your answer: "] * len(SAMPLE_QUESTIONS),
        )
        self.assertEqual(
            sum(event == ("output", "Welcome to the quiz!") for event in events), 1
        )
        self.assertEqual(
            [event[1] for event in events if event[0] == "output" and event[1].startswith("\nQuestion ")],
            [
                f"\nQuestion {number}: {question['question']}"
                for number, question in enumerate(SAMPLE_QUESTIONS, start=1)
            ],
        )
        self.assertEqual(
            events[-2], ("output", "\nYou scored 3 out of 5.")
        )
        self.assertEqual(
            events[-1], ("output", "Weighted score: 4 out of 9 (44%).")
        )

    def test_play_quiz_treats_invalid_answers_as_incorrect_without_reasking(self):
        answer_values = ("", " \t ", "E", "1", "AB")

        result, events, answers = self._play_quiz_with_answers(answer_values)

        self.assertEqual(result, (0, len(SAMPLE_QUESTIONS)))
        self.assertEqual(answers.call_count, len(SAMPLE_QUESTIONS))
        self.assertEqual(
            [call.args[0] for call in answers.call_args_list],
            ["Your answer: "] * len(SAMPLE_QUESTIONS),
        )
        self.assertEqual(
            [
                text
                for kind, text in events
                if kind == "output" and text.startswith("Invalid character.")
            ],
            [
                (
                    f"Invalid character. The correct answer is "
                    f"{question['correct_answer']}) "
                    f"{question['options'][question['correct_answer']]}.")
                for question in SAMPLE_QUESTIONS
            ],
        )
        self.assertFalse(
            any(
                kind == "output"
                and (text == "Correct!" or text.startswith("Not quite."))
                for kind, text in events
            )
        )
        self.assertEqual(events[-2], ("output", f"\nYou scored 0 out of {len(SAMPLE_QUESTIONS)}."))
        self.assertEqual(events[-1], ("output", "Weighted score: 0 out of 9 (0%)."))

    def test_play_quiz_with_all_correct_answers_shows_full_score(self):
        answer_values = [question["correct_answer"] for question in SAMPLE_QUESTIONS]

        result, events, answers = self._play_quiz_with_answers(answer_values)

        self.assertEqual(result, (len(SAMPLE_QUESTIONS), len(SAMPLE_QUESTIONS)))
        self.assertEqual(answers.call_count, len(SAMPLE_QUESTIONS))
        self.assertEqual(
            [text for kind, text in events if kind == "output"].count("Correct!"),
            len(SAMPLE_QUESTIONS),
        )
        self.assertFalse(
            any(
                kind == "output" and text.startswith("Not quite.")
                for kind, text in events
            )
        )
        self.assertEqual(
            events[-1],
            ("output", "Weighted score: 9 out of 9 (100%)."),
        )
        self.assertEqual(
            events[-2],
            (
                "output",
                f"\nYou scored {len(SAMPLE_QUESTIONS)} out of "
                f"{len(SAMPLE_QUESTIONS)}.",
            ),
        )

    def test_play_quiz_with_all_incorrect_answers_reveals_each_correct_choice(self):
        answer_values = [
            next(label for label in "ABCD" if label != question["correct_answer"])
            for question in SAMPLE_QUESTIONS
        ]

        result, events, answers = self._play_quiz_with_answers(answer_values)

        self.assertEqual(result, (0, len(SAMPLE_QUESTIONS)))
        self.assertEqual(answers.call_count, len(SAMPLE_QUESTIONS))
        self.assertEqual(
            [
                text
                for kind, text in events
                if kind == "output" and text.startswith("Not quite.")
            ],
            [
                (
                    f"Not quite. The correct answer is "
                    f"{question['correct_answer']}) "
                    f"{question['options'][question['correct_answer']]}.")
                for question in SAMPLE_QUESTIONS
            ],
        )
        self.assertFalse(
            any(
                kind == "output" and text == "Correct!"
                for kind, text in events
            )
        )
        self.assertEqual(events[-2], ("output", f"\nYou scored 0 out of {len(SAMPLE_QUESTIONS)}."))
        self.assertEqual(events[-1], ("output", "Weighted score: 0 out of 9 (0%)."))


class TestRunQuizFromFile(unittest.TestCase):
    def test_file_backed_game_presents_questions_once_in_order_and_displays_scores(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "questions.json"
            file_path.write_text(
                json.dumps({"questions": SAMPLE_QUESTIONS}), encoding="utf-8"
            )
            answers = Mock(side_effect=["B", "C", "A", "A", "B"])
            output = []

            quiz.run_quiz_from_file(
                str(file_path), answers, output.append
            )

        question_prompts = [
            text for text in output if text.startswith("\nQuestion ")
        ]
        self.assertEqual(
            question_prompts,
            [
                f"\nQuestion {number}: {question['question']}"
                for number, question in enumerate(SAMPLE_QUESTIONS, start=1)
            ],
        )
        self.assertEqual(answers.call_count, len(SAMPLE_QUESTIONS))
        self.assertEqual(
            output[-2:],
            [
                "\nYou scored 4 out of 5.",
                "Weighted score: 6 out of 9 (67%).",
            ],
        )


class TestPlayRoundQuestionOrder(unittest.TestCase):
    def test_round_uses_shuffled_order_once_without_mutating_the_question_list(self):
        questions = list(SAMPLE_QUESTIONS)
        original_questions = list(questions)
        shuffled_questions = list(reversed(questions))
        shuffle_calls = []
        output = []
        clock_values = iter([0, 1, 3, 6, 10, 15, 21, 28, 36, 45])

        def reverse_in_place(items):
            shuffle_calls.append(items)
            items.reverse()

        results = quiz.play_round(
            questions,
            {question["question"]: 1 for question in questions},
            Mock(side_effect=[q["correct_answer"] for q in shuffled_questions]),
            output.append,
            lambda: next(clock_values),
            reverse_in_place,
        )

        question_prompts = [
            text for text in output if text.startswith("\nQuestion ")
        ]
        self.assertEqual(
            question_prompts,
            [
                f"\nQuestion {number}: {question['question']}"
                for number, question in enumerate(shuffled_questions, start=1)
            ],
        )
        self.assertEqual(len(shuffle_calls), 1)
        self.assertIsNot(shuffle_calls[0], questions)
        self.assertEqual(questions, original_questions)
        self.assertEqual(
            results,
            [
                round_rules.QuestionResult(question, True, elapsed)
                for question, elapsed in zip(shuffled_questions, (1, 3, 5, 7, 9))
            ],
        )


class TestPlayRoundResponseTiming(unittest.TestCase):
    def test_records_elapsed_time_and_correctness_for_all_answer_kinds(self):
        questions = SAMPLE_QUESTIONS[:4]
        clock_values = iter([0, 0.5, 1, 4, 10, 12, 12.5, 14])
        answers = Mock(side_effect=["B", "A", "x", ""])

        results = quiz.play_round(
            questions,
            {question["question"]: 1 for question in questions},
            answers,
            Mock(),
            lambda: next(clock_values),
            Mock(),
        )

        self.assertEqual(
            results,
            [
                round_rules.QuestionResult(questions[0], True, 0.5),
                round_rules.QuestionResult(questions[1], False, 3),
                round_rules.QuestionResult(questions[2], False, 2),
                round_rules.QuestionResult(questions[3], False, 1.5),
            ],
        )


class TestPlayRoundClockOrdering(unittest.TestCase):
    def test_clock_starts_after_choices_and_stops_immediately_after_input(self):
        question = SAMPLE_QUESTIONS[1]
        events = []
        clock_values = iter([7, 9])

        def output_fn(text):
            events.append(("output", text))

        def input_fn(prompt):
            events.append(("input", prompt))
            return question["correct_answer"]

        def clock_fn():
            value = next(clock_values)
            events.append(("clock", value))
            return value

        quiz.play_round(
            [question],
            {question["question"]: 3},
            input_fn,
            output_fn,
            clock_fn,
            Mock(),
        )

        question_start = events.index(
            ("output", f"\nQuestion 1: {question['question']}")
        )
        self.assertEqual(
            events[question_start : question_start + 8],
            [
                ("output", f"\nQuestion 1: {question['question']}"),
                *[
                    ("output", f"{label}) {choice}")
                    for label, choice in question["options"].items()
                ],
                ("clock", 7),
                ("input", "Your answer: "),
                ("clock", 9),
            ],
        )


class TestPlayRoundWeightedResults(unittest.TestCase):
    def test_round_summary_uses_the_supplied_weights(self):
        questions = [SAMPLE_QUESTIONS[1], SAMPLE_QUESTIONS[0]]
        weights = {
            questions[0]["question"]: 3,
            questions[1]["question"]: 2,
        }
        answers = Mock(side_effect=["C", "A"])
        output = []
        clock_values = iter([0, 1, 2, 3])

        result = quiz.play_round(
            questions,
            weights,
            answers,
            output.append,
            lambda: next(clock_values),
            Mock(),
        )

        self.assertEqual(
            result,
            [
                round_rules.QuestionResult(questions[0], True, 1),
                round_rules.QuestionResult(questions[1], False, 1),
            ],
        )
        self.assertEqual(
            output[-2:],
            [
                "\nYou scored 1 out of 2.",
                "Weighted score: 3 out of 5 (60%).",
            ],
        )


class TestWeightedScoreOverrides(unittest.TestCase):
    def test_calculate_weighted_score_uses_custom_question_weights(self):
        question = SAMPLE_QUESTIONS[1]
        weights = {question["question"]: 3}

        self.assertEqual(
            quiz.calculate_weighted_score([question], [True], weights),
            (3, 3, 100),
        )

    def test_calculate_weighted_score_defaults_to_difficulty_weights(self):
        question = SAMPLE_QUESTIONS[1]

        self.assertEqual(
            quiz.calculate_weighted_score([question], [True]), (2, 2, 100)
        )
