
def generate_mock_response(topic, difficulty, num_questions):
    """
    Generates sample interview questions
    for local application testing.
    """

    questions = []

    for i in range(1, num_questions + 1):
        question = {
            "question": f"What is an important concept in {topic}? (Question {i})",
            "answer": f"This is a sample {difficulty.lower()}-level answer about {topic}.",
            "example": f"A practical example related to {topic}.",
            "follow_up": f"Can you explain another application of {topic}?"
        }

        questions.append(question)

    return questions
