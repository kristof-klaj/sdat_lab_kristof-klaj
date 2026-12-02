import json
import tempfile
import unittest
from pathlib import Path

from question_loader import QuestionDataError, load_questions


def make_question(number):
    return {
        "question": f"Question {number}?",
        "options": {
            "A": f"Option A{number}",
            "B": f"Option B{number}",
            "C": f"Option C{number}",
            "D": f"Option D{number}",
        },
        "correct_answer": "B",
        "difficulty": ("easy", "medium", "hard")[(number - 1) % 3],
    }


class TestLoadValidQuestionData(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.file_path = Path(temporary_directory.name) / "questions.json"

    def _write_json(self, payload):
        self.file_path.write_text(json.dumps(payload), encoding="utf-8")
        return str(self.file_path)

    def test_loads_question_text_options_answer_and_difficulty(self):
        questions = [make_question(number) for number in range(1, 6)]
        file_path = self._write_json({"questions": questions})

        loaded_questions = load_questions(file_path)

        self.assertEqual(loaded_questions, questions)


class TestRejectInvalidQuestionData(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.file_path = Path(temporary_directory.name) / "questions.json"

    def _write_json(self, payload):
        self.file_path.write_text(json.dumps(payload), encoding="utf-8")
        return str(self.file_path)

    def _assert_invalid_questions_rejected(self, questions):
        file_path = self._write_json({"questions": questions})
        with self.assertRaises(QuestionDataError):
            load_questions(file_path)

    def test_missing_file_raises_question_data_error(self):
        with self.assertRaises(QuestionDataError):
            load_questions(str(self.file_path))

    def test_unreadable_directory_path_raises_question_data_error(self):
        with self.assertRaises(QuestionDataError):
            load_questions(str(self.file_path.parent))

    def test_invalid_json_raises_question_data_error(self):
        self.file_path.write_text("{not valid JSON", encoding="utf-8")

        with self.assertRaises(QuestionDataError):
            load_questions(str(self.file_path))

    def test_fewer_than_five_questions_are_rejected(self):
        self._assert_invalid_questions_rejected(
            [make_question(number) for number in range(1, 5)]
        )

    def test_each_required_question_field_is_required(self):
        for field in ("question", "options", "correct_answer", "difficulty"):
            with self.subTest(field=field):
                questions = [make_question(number) for number in range(1, 6)]
                del questions[2][field]
                self._assert_invalid_questions_rejected(questions)

    def test_empty_or_whitespace_question_text_is_rejected(self):
        for question_text in ("", " \t\n "):
            with self.subTest(question_text=question_text):
                questions = [make_question(number) for number in range(1, 6)]
                questions[2]["question"] = question_text
                self._assert_invalid_questions_rejected(questions)

    def test_options_must_have_exactly_four_entries(self):
        for option_count in (3, 5):
            with self.subTest(option_count=option_count):
                questions = [make_question(number) for number in range(1, 6)]
                options = questions[2]["options"]
                if option_count == 3:
                    del options["D"]
                else:
                    options["E"] = "Option E"
                self._assert_invalid_questions_rejected(questions)

    def test_options_must_use_exactly_a_through_d_labels(self):
        questions = [make_question(number) for number in range(1, 6)]
        options = questions[2]["options"]
        options["E"] = options.pop("D")

        self._assert_invalid_questions_rejected(questions)

    def test_option_text_must_not_be_empty_or_whitespace(self):
        for option_text in ("", " \t\n "):
            with self.subTest(option_text=option_text):
                questions = [make_question(number) for number in range(1, 6)]
                questions[2]["options"]["C"] = option_text
                self._assert_invalid_questions_rejected(questions)

    def test_correct_answer_must_be_an_option_label(self):
        questions = [make_question(number) for number in range(1, 6)]
        questions[2]["correct_answer"] = "E"

        self._assert_invalid_questions_rejected(questions)

    def test_difficulty_must_be_supported(self):
        for difficulty in ("expert", ""):
            with self.subTest(difficulty=difficulty):
                questions = [make_question(number) for number in range(1, 6)]
                questions[2]["difficulty"] = difficulty
                self._assert_invalid_questions_rejected(questions)

    def test_one_invalid_question_is_not_silently_skipped(self):
        questions = [make_question(number) for number in range(1, 7)]
        questions[2]["difficulty"] = "expert"

        self._assert_invalid_questions_rejected(questions)


if __name__ == "__main__":
    unittest.main()
