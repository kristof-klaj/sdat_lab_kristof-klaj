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
    def test_play_quiz_shows_choices_gives_feedback_and_asks_once_per_question(self):
        answers = Mock(side_effect=[" b ", "X", "", "A", " b "])
        output = []

        result = play_quiz(input_fn=answers, output_fn=output.append)

        self.assertEqual(result, (3, 5))
        self.assertEqual(answers.call_count, len(QUESTIONS))
        displayed = "\n".join(output)
        self.assertIn("A) func", displayed)
        self.assertIn("B) def", displayed)
        self.assertIn("Correct!", displayed)
        self.assertIn("Not quite. The correct answer is C) dictionary.", displayed)
        self.assertIn("You scored 3 out of 5.", displayed)
