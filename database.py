
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import os
from dotenv import load_dotenv
from datetime import datetime, timezone

load_dotenv()

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/"
)

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client["interview_assistant"]

sessions_collection = db["interview_sessions"]


def check_connection():
    try:
        client.admin.command("ping")
        return True

    except ConnectionFailure:
        return False

def save_session(topic, difficulty, questions):
    session = {
        "topic": topic,
        "difficulty": difficulty,
        "num_questions": len(questions),
        "questions": questions,
        "created_at": datetime.now(timezone.utc)
    }

    result = sessions_collection.insert_one(session)

    return str(result.inserted_id)


def get_sessions():
    return list(
        sessions_collection.find().sort(
            "created_at", -1
        )
    )


def get_session_by_id(session_id):
    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        return sessions_collection.find_one({
            "_id": ObjectId(session_id)
        })
    except InvalidId:
        return None

def save_evaluation(session_id, index, user_answer, evaluation):
    from bson import ObjectId

    sessions_collection.update_one(
        {"_id": ObjectId(session_id)},
        {"$set": {
            f"questions.{index}.user_answer": user_answer,
            f"questions.{index}.evaluation": evaluation
        }}
    )


def get_dashboard_stats():
    sessions = get_sessions()

    total_sessions = len(sessions)
    total_questions = 0
    total_evaluated = 0
    total_score = 0
    topic_counts = {}

    for session in sessions:
        questions = session.get("questions", [])

        total_questions += len(questions)

        topic = session.get("topic", "Unknown")
        topic_counts[topic] = topic_counts.get(topic, 0) + 1

        for question in questions:
            evaluation = question.get("evaluation")

            if evaluation:
                total_evaluated += 1
                total_score += evaluation.get("score", 0)

    average_score = (
        round(total_score / total_evaluated, 2)
        if total_evaluated else 0
    )

    return {
        "total_sessions": total_sessions,
        "total_questions": total_questions,
        "total_evaluated": total_evaluated,
        "average_score": average_score,
        "topic_counts": topic_counts
    }


def get_session_performance():
    sessions = get_sessions()
    performance = []

    for session in sessions:
        scores = []

        for question in session.get("questions", []):
            evaluation = question.get("evaluation")

            if evaluation:
                scores.append(evaluation.get("score", 0))

        if scores:
            performance.append({
                "topic": session.get("topic", "Unknown"),
                "date": session.get("created_at"),
                "average_score": round(sum(scores) / len(scores), 2)
            })

    return performance
