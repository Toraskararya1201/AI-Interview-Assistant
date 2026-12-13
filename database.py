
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