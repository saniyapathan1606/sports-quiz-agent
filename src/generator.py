import json
import re
import ollama
from pydantic import BaseModel, Field

from src.database import search_database
from src.search import get_live_news

# 1. Define strict Pydantic models for structure enforcement
class QuizQuestion(BaseModel):
    question: str = Field(description="The sports trivia question text")
    options: list[str] = Field(description="List of exactly 4 choices")
    answer: str = Field(description="The exact correct option matching one of the options")

class QuizResponse(BaseModel):
    questions: list[QuizQuestion] = Field(description="List of quiz questions")


def extract_json(text):
    text = text.strip()
    text = re.sub(r"^```json", "", text, flags=re.IGNORECASE).strip()
    text = re.sub(r"^```", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    return text


def normalize_quiz(data):
    if isinstance(data, list):
        return data
    if not isinstance(data, dict):
        return []
    if "questions" in data and isinstance(data["questions"], list):
        return data["questions"]
    if "quiz" in data and isinstance(data["quiz"], list):
        return data["quiz"]
    if "data" in data and isinstance(data["data"], list):
        return data["data"]
    if all(isinstance(v, dict) for v in data.values()):
        return list(data.values())
    return []


def generate_quiz(
    sport="Cricket",
    difficulty="Easy",
    num_questions=5,
):
    # Truncate context inputs to speed up prompt evaluation/tokens processing
    history = search_database(sport=sport, query=sport)
    history = history[:1200] if history else "No history available."
    
    news = get_live_news(sport)
    news = news[:1200] if news else "No news available."

    prompt = f"""
You are an expert Sports Quiz Generator.
Use the provided historical facts and latest news to generate EXACTLY {num_questions} multiple-choice questions for a {difficulty} level.

Historical Facts:
{history}

Latest News:
{news}

Rules:
- Generate a list containing EXACTLY {num_questions} questions (no more, no less).
- Each question must have exactly 4 choices in options.
- The answer field must textually match one of the options.
"""

    try:
        # Pass Pydantic schema model directly into the format parameter for guaranteed compliance
        response = ollama.chat(
            model="qwen2.5:7b",
            format=QuizResponse.model_json_schema(),
            options={
                "temperature": 0.3,  # Lower temperature for faster, more deterministic counts
                "num_predict": 2048,
            },
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        text = response["message"]["content"]
        data = json.loads(extract_json(text))
        quiz = normalize_quiz(data)

    except Exception as e:
        print(f"\nERROR GENERATING QUIZ: {e}\n")
        return []

    cleaned = []
    for q in quiz:
        if not isinstance(q, dict):
            continue

        question = q.get("question", "")
        options = q.get("options", [])
        answer = q.get("answer", "")

        if not question or not options:
            continue

        cleaned.append(
            {
                "question": str(question).strip(),
                "options": [str(x).strip() for x in options],
                "answer": str(answer).strip(),
            }
        )

    # Slice defensively in case the model returns extra items despite constraints
    return cleaned[:num_questions]