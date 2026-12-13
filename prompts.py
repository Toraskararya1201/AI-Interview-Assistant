import textwrap

def build_question_prompt(topic, difficulty, num_questions=10):

    prompt = f"""
        You are an experienced technical interviewer.

        Topic: {topic}
        Difficulty: {difficulty}
        Number of questions: {num_questions}

        Generate relevant questions with explanations
        and practical examples.
    """

    return textwrap.dedent(prompt).strip()

if __name__ == "__main__":

    prompt = build_question_prompt(
        topic="Data Structures",
        difficulty="Beginner",
        num_questions=10
        
    )

    print(prompt)