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
