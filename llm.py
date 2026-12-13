import os
from functools import lru_cache

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field, ValidationError

from prompts import (
    SYSTEM_INSTRUCTION,
    build_evaluation_prompt,
    build_question_prompt,
)

load_dotenv()

DEFAULT_MODEL = "gemini-3.5-flash-lite"
VALID_DIFFICULTIES = ["Beginner", "Intermediate", "Advanced"]
MAX_ANSWER_CHARS = 3000


class Question(BaseModel):
    question: str = Field(min_length=1)
    answer: str = Field(min_length=1)
    example: str
    follow_up: str


class QuestionSet(BaseModel):
    questions: list[Question]


class Evaluation(BaseModel):
    score: int = Field(ge=0, le=10)
    strengths: str
    improvements: str
    better_answer: str


class LLMError(RuntimeError):
    """An error with a message that is safe to show to the user."""


@lru_cache(maxsize=1)
def get_client():
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise LLMError("GEMINI_API_KEY is missing. Add it to your .env file.")
    return genai.Client(api_key=api_key)


def _friendly_error(error):
    status = getattr(error, "status_code", None) or getattr(error, "code", None)
    messages = {
        400: "The request was rejected. Check your API key and model name.",
        401: "Invalid API key.",
        403: "This API key does not have permission to use the model.",
        404: "Model not found. Check GEMINI_MODEL in your .env file.",
        429: "Rate limit reached. Wait a minute and try again.",
    }
    if status in messages:
        return messages[status]
    if isinstance(status, int) and status >= 500:
        return "Gemini is busy right now. Please try again."
    return f"Gemini call failed: {type(error).__name__}: {error}"

def _ask_llm(prompt, schema):
    """Send a prompt and return a validated object of type `schema`."""
    client = get_client()

    for _ in range(2):  # one extra try if the reply is badly formed
        try:
            interaction = client.interactions.create(
                model=os.getenv("GEMINI_MODEL") or DEFAULT_MODEL,
                input=prompt,
                system_instruction=SYSTEM_INSTRUCTION,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": schema.model_json_schema(),
                },
                generation_config={"thinking_level": "low"},
                store=False,
                timeout=120,
            )
        except Exception as error:
            raise LLMError(_friendly_error(error)) from error

        try:
            return schema.model_validate_json(interaction.output_text or "")
        except ValidationError:
            continue

    raise LLMError("The model returned an invalid response. Please try again.")

def generate_response(topic, difficulty, num_questions, previous=()):
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("Topic cannot be empty.")

    if difficulty not in VALID_DIFFICULTIES:
        raise ValueError("Invalid difficulty level.")

    if not isinstance(num_questions, int) or isinstance(num_questions, bool):
        raise ValueError("Question count must be an integer.")

    if not 1 <= num_questions <= 10:
        raise ValueError("Question count must be between 1 and 10.")

    prompt = build_question_prompt(
        topic.strip(), difficulty, num_questions, previous
    )
    questions = _ask_llm(prompt, QuestionSet).questions

    if not questions:
        raise ValueError("Please enter a technical topic.")

    if len(questions) < num_questions:
        raise LLMError("The model returned too few questions. Please try again.")

    return [q.model_dump() for q in questions[:num_questions]]


def evaluate_answer(question, reference, candidate):
    if not isinstance(candidate, str) or not candidate.strip():
        raise ValueError("Write your answer first.")

    if len(candidate) > MAX_ANSWER_CHARS:
        raise ValueError(f"Keep your answer under {MAX_ANSWER_CHARS} characters.")

    prompt = build_evaluation_prompt(question, reference, candidate.strip())
    return _ask_llm(prompt, Evaluation).model_dump()