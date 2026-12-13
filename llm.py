
from mock_llm import generate_mock_response

VALID_DIFFICULTIES = [
    "Beginner",
    "Intermediate",
    "Advanced"
]

def generate_response(topic, difficulty, num_questions):

    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("Topic cannot be empty.")

    if difficulty not in VALID_DIFFICULTIES:
        raise ValueError("Invalid difficulty level.")

    if not isinstance(num_questions, int) or isinstance(num_questions, bool):
        raise ValueError("Question count must be an integer.")

    if not 1 <= num_questions <= 10:
        raise ValueError("Question count must be between 1 and 10.")

    response = generate_mock_response(
        topic.strip(),
        difficulty,
        num_questions
    )

    if not isinstance(response, list):
        raise RuntimeError("Invalid response received.")

    if len(response) != num_questions:
        raise RuntimeError("Unexpected number of questions generated.")

    return response
