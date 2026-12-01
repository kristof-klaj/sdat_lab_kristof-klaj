import unittest
from unittest.mock import Mock

from quiz import QUESTIONS, calculate_score, is_correct_answer, play_quiz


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
                        self.assertTrue(is_correct_answer(answer, correct_answer))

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
                self.assertFalse(is_correct_answer(answer, "B"))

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
                self.assertFalse(is_correct_answer(answer, "B"))


class TestQuestionData(unittest.TestCase):
    def test_questions_include_at_least_five_items(self):
        self.assertGreaterEqual(len(QUESTIONS), 5)

    def test_question_text_is_nonempty_and_not_only_whitespace(self):
        for index, question in enumerate(QUESTIONS):
            with self.subTest(question_index=index):
                text = question["question"]
                self.assertIsInstance(text, str)
                self.assertTrue(text.strip())

    def test_each_question_has_exactly_the_a_to_d_options(self):
        for index, question in enumerate(QUESTIONS):
            with self.subTest(question_index=index):
                self.assertEqual(set(question["options"]), {"A", "B", "C", "D"})

    def test_option_text_is_nonempty_and_not_only_whitespace(self):
        for index, question in enumerate(QUESTIONS):
            with self.subTest(question_index=index):
                for label, text in question["options"].items():
                    with self.subTest(option=label):
                        self.assertIsInstance(text, str)
                        self.assertTrue(text.strip())

    def test_correct_answer_is_the_key_of_an_option(self):
        for index, question in enumerate(QUESTIONS):
            with self.subTest(question_index=index):
                self.assertIn(question["correct_answer"], question["options"])

    def test_question_texts_are_unique(self):
        question_texts = [question["question"] for question in QUESTIONS]
        for index, text in enumerate(question_texts):
            with self.subTest(question_index=index):
                self.assertEqual(question_texts.count(text), 1)

    def test_option_texts_are_unique_within_each_question(self):
        for index, question in enumerate(QUESTIONS):
            with self.subTest(question_index=index):
                option_texts = list(question["options"].values())
                self.assertEqual(len(option_texts), len(set(option_texts)))


class TestScoreCalculation(unittest.TestCase):
    def test_calculate_score_returns_correct_and_total_counts(self):
        self.assertEqual(calculate_score([True, False, True, False, True]), (3, 5))

    def test_calculate_score_handles_no_questions(self):
        self.assertEqual(calculate_score([]), (0, 0))


class TestPlayQuiz(unittest.TestCase):
    def _play_quiz_with_answers(self, answer_values):
        events = []
        answer_iterator = iter(answer_values)

        def provide_answer(prompt):
            events.append(("input", prompt))
            return next(answer_iterator)

        answers = Mock(side_effect=provide_answer)
        result = play_quiz(
            input_fn=answers,
            output_fn=lambda text: events.append(("output", text)),
        )
        return result, events, answers

    def test_play_quiz_presents_every_question_once_in_order_with_feedback_after_each_answer(self):
        answer_values = [" b ", "X", "", "A", " b "]
        correct_results = [True, False, False, True, True]
        result, events, answers = self._play_quiz_with_answers(answer_values)

        expected_events = [("output", "Welcome to the quiz!")]
        for number, (question, is_correct) in enumerate(
            zip(QUESTIONS, correct_results), start=1
        ):
            expected_events.append(
                ("output", f"\nQuestion {number}: {question['question']}")
            )
            expected_events.extend(
                ("output", f"{label}) {choice}")
                for label, choice in question["options"].items()
            )
            expected_events.append(("input", "Your answer: "))
            if is_correct:
                expected_events.append(("output", "Correct!"))
            else:
                label = question["correct_answer"]
                choice = question["options"][label]
                if answer_values[number - 1].strip().upper() not in {
                    "A",
                    "B",
                    "C",
                    "D",
                }:
                    expected_events.append(
                        (
                            "output",
                            f"Invalid character. The correct answer is "
                            f"{label}) {choice}.",
                        )
                    )
                else:
                    expected_events.append(
                        (
                            "output",
                            f"Not quite. The correct answer is {label}) {choice}.",
                        )
                    )
        expected_events.append(("output", "\nYou scored 3 out of 5."))

        self.assertEqual(result, (3, 5))
        self.assertEqual(events, expected_events)
        self.assertEqual(answers.call_count, len(QUESTIONS))
        self.assertEqual(
            [call.args[0] for call in answers.call_args_list],
            ["Your answer: "] * len(QUESTIONS),
        )
        self.assertEqual(
            sum(event == ("output", "Welcome to the quiz!") for event in events), 1
        )
        self.assertEqual(
            [event[1] for event in events if event[0] == "output" and event[1].startswith("\nQuestion ")],
            [
                f"\nQuestion {number}: {question['question']}"
                for number, question in enumerate(QUESTIONS, start=1)
            ],
        )
        self.assertEqual(events[-1], ("output", "\nYou scored 3 out of 5."))

    def test_play_quiz_treats_invalid_answers_as_incorrect_without_reasking(self):
        answer_values = ("", " \t ", "E", "1", "AB")

        result, events, answers = self._play_quiz_with_answers(answer_values)

        self.assertEqual(result, (0, len(QUESTIONS)))
        self.assertEqual(answers.call_count, len(QUESTIONS))
        self.assertEqual(
            [call.args[0] for call in answers.call_args_list],
            ["Your answer: "] * len(QUESTIONS),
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
                for question in QUESTIONS
            ],
        )
        self.assertFalse(
            any(
                kind == "output"
                and (text == "Correct!" or text.startswith("Not quite."))
                for kind, text in events
            )
        )
        self.assertEqual(events[-1], ("output", f"\nYou scored 0 out of {len(QUESTIONS)}."))

    def test_play_quiz_with_all_correct_answers_shows_full_score(self):
        answer_values = [question["correct_answer"] for question in QUESTIONS]

        result, events, answers = self._play_quiz_with_answers(answer_values)

        self.assertEqual(result, (len(QUESTIONS), len(QUESTIONS)))
        self.assertEqual(answers.call_count, len(QUESTIONS))
        self.assertEqual(
            [text for kind, text in events if kind == "output"].count("Correct!"),
            len(QUESTIONS),
        )
        self.assertFalse(
            any(
                kind == "output" and text.startswith("Not quite.")
                for kind, text in events
            )
        )
        self.assertEqual(
            events[-1],
            ("output", f"\nYou scored {len(QUESTIONS)} out of {len(QUESTIONS)}."),
        )

    def test_play_quiz_with_all_incorrect_answers_reveals_each_correct_choice(self):
        answer_values = [
            next(label for label in "ABCD" if label != question["correct_answer"])
            for question in QUESTIONS
        ]

        result, events, answers = self._play_quiz_with_answers(answer_values)

        self.assertEqual(result, (0, len(QUESTIONS)))
        self.assertEqual(answers.call_count, len(QUESTIONS))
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
                for question in QUESTIONS
            ],
        )
        self.assertFalse(
            any(
                kind == "output" and text == "Correct!"
                for kind, text in events
            )
        )
        self.assertEqual(events[-1], ("output", f"\nYou scored 0 out of {len(QUESTIONS)}."))
