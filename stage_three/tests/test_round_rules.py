import unittest

import round_rules


def make_question(number, difficulty):
    return {
        "question": f"Question {number}?",
        "options": {
            "A": f"Option A{number}",
            "B": f"Option B{number}",
            "C": f"Option C{number}",
            "D": f"Option D{number}",
        },
        "correct_answer": "B",
        "difficulty": difficulty,
    }


def make_result(question, correct, elapsed_seconds):
    return round_rules.QuestionResult(question, correct, elapsed_seconds)


class TestAverageResponseTime(unittest.TestCase):
    def test_average_includes_incorrect_responses(self):
        questions = [
            make_question(1, "easy"),
            make_question(2, "medium"),
            make_question(3, "hard"),
        ]
        results = [
            make_result(questions[0], True, 2),
            make_result(questions[1], False, 4),
            make_result(questions[2], False, 9),
        ]

        self.assertEqual(round_rules.average_response_time(results), 5)


class TestFastCorrectQuestions(unittest.TestCase):
    def test_only_correct_answers_strictly_faster_than_average_are_fast(self):
        questions = [
            make_question(number, "easy")
            for number in range(1, 5)
        ]
        results = [
            make_result(questions[0], True, 2),
            make_result(questions[1], True, 5),
            make_result(questions[2], False, 4),
            make_result(questions[3], False, 9),
        ]

        self.assertEqual(
            round_rules.fast_correct_questions(results), [questions[0]]
        )


class TestNextQuestionPool(unittest.TestCase):
    def _pool_scenario(self, question_count, fast_count):
        questions = [
            make_question(number, ("easy", "medium", "hard")[number % 3])
            for number in range(question_count)
        ]
        results = [
            make_result(question, True, 1 if index < fast_count else 9)
            for index, question in enumerate(questions)
        ]
        return questions, results

    def test_eight_questions_can_drop_two_fast_correct_questions(self):
        questions, results = self._pool_scenario(8, 2)

        self.assertEqual(
            round_rules.next_question_pool(questions, results), questions[2:]
        )

    def test_six_questions_can_drop_one_fast_correct_question(self):
        questions, results = self._pool_scenario(6, 1)

        self.assertEqual(
            round_rules.next_question_pool(questions, results), questions[1:]
        )

    def test_six_questions_drop_only_the_first_of_two_fast_correct_questions(self):
        questions, results = self._pool_scenario(6, 2)

        self.assertEqual(
            round_rules.next_question_pool(questions, results),
            [questions[1], *questions[3:]],
        )

    def test_five_questions_keep_all_questions(self):
        questions, results = self._pool_scenario(5, 1)

        self.assertEqual(
            round_rules.next_question_pool(questions, results), questions
        )


class TestNextRoundWeights(unittest.TestCase):
    def test_correct_fast_answers_keep_their_difficulty_weights(self):
        questions = [
            make_question(1, "easy"),
            make_question(2, "medium"),
            make_question(3, "hard"),
        ]
        results = [
            make_result(questions[0], True, 2),
            make_result(questions[1], True, 9.9),
            make_result(questions[2], True, 3),
        ]

        self.assertEqual(
            round_rules.next_round_weights(results),
            {
                question["question"]: weight
                for question, weight in zip(questions, (1, 2, 3))
            },
        )

    def test_incorrect_answers_increase_each_base_weight_by_one(self):
        questions = [
            make_question(1, "easy"),
            make_question(2, "medium"),
            make_question(3, "hard"),
        ]
        results = [
            make_result(question, False, 1)
            for question in questions
        ]

        self.assertEqual(
            round_rules.next_round_weights(results),
            {
                question["question"]: weight
                for question, weight in zip(questions, (2, 3, 4))
            },
        )

    def test_ten_seconds_increases_weight_but_nine_point_nine_does_not(self):
        questions = [
            make_question(1, "medium"),
            make_question(2, "medium"),
        ]
        results = [
            make_result(questions[0], True, 10),
            make_result(questions[1], True, 9.9),
        ]

        self.assertEqual(
            round_rules.next_round_weights(results),
            {
                questions[0]["question"]: 3,
                questions[1]["question"]: 2,
            },
        )

    def test_wrong_and_slow_answer_increases_weight_only_once(self):
        question = make_question(1, "hard")
        results = [make_result(question, False, 15)]

        self.assertEqual(
            round_rules.next_round_weights(results),
            {question["question"]: 4},
        )


if __name__ == "__main__":
    unittest.main()
