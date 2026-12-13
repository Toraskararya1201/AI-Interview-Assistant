
from database import (
    check_connection,
    save_session,
    get_sessions,
    get_session_by_id
)

def test_database():

    if not check_connection():
        print("MongoDB connection failed!")
        return

    print("MongoDB connected successfully!")

    sample_questions = [
        {
            "question": "What is Python?",
            "answer": "Python is a high-level programming language.",
            "example": "Using Python to automate tasks.",
            "follow_up": "What are Python's main features?"
        }
    ]

    session_id = save_session(
        "Python",
        "Beginner",
        sample_questions
    )

    print("Session saved:", session_id)

    sessions = get_sessions()
    print("Total sessions:", len(sessions))

    saved_session = get_session_by_id(session_id)

    if saved_session:
        print("Session retrieved successfully!")
        print("Topic:", saved_session["topic"])


if __name__ == "__main__":
    test_database()
