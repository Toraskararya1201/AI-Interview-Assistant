
import unittest
from llm import generate_response


class TestInterviewAssistant(unittest.TestCase):

    def test_valid_input(self):
        result = generate_response("Python  ", "Beginner", 5)
        self.assertEqual(len(result), 5)

    def test_empty_topic(self):
        with self.assertRaises(ValueError):
            generate_response("", "Beginner", 5)

    def test_invalid_difficulty(self):
        with self.assertRaises(ValueError):
            generate_response("Python", "Expert", 5)

    def test_invalid_question_count(self):
        with self.assertRaises(ValueError):
            generate_response("Python", "Beginner", 15)

    def test_response_structure(self):
        result = generate_response("SQL", "Advanced", 3)

        required_fields = [
            "question",
            "answer",
            "example",
            "follow_up"
        ]

        for item in result:
            for field in required_fields:
                self.assertIn(field, item)


if __name__ == "__main__":
    unittest.main()
