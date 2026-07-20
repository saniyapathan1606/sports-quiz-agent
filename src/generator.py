import json
import re

from groq import Groq

from src.config import GROQ_API_KEY
from src.database import search_database
from src.search import get_live_news

client = Groq(api_key=GROQ_API_KEY)


def extract_json(text):
    """Remove markdown code fences if present."""
    text = text.strip()
    text = re.sub(r"^```json", "", text, flags=re.IGNORECASE).strip()
    text = re.sub(r"^```", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    return text


def normalize_quiz(data):
    """Normalize different JSON formats into a list."""

    if isinstance(data, list):
        return data

    if not isinstance(data, dict):
        return []

    # {"questions":[...]}
    if "questions" in data and isinstance(data["questions"], list):
        return data["questions"]

    # {"quiz":[...]}
    if "quiz" in data and isinstance(data["quiz"], list):
        return data["quiz"]

    # {"data":[...]}
    if "data" in data and isinstance(data["data"], list):
        return data["data"]

    # Single question
    if (
        "question" in data
        and "options" in data
        and "answer" in data
    ):
        return [data]

    # {"question1":{}, "question2":{}}
    if all(isinstance(v, dict) for v in data.values()):
        return list(data.values())

    return []


def generate_quiz(
    sport="Cricket",
    difficulty="Easy",
    num_questions=5,
):
    history = search_database(
        sport=sport,
        query=sport,
    )

    history = history[:1200] if history else "No historical facts available."

    news = get_live_news(sport)

    news = news[:1200] if news else "No recent news available."

    prompt = f"""
You are an expert Sports Quiz Generator.

Generate EXACTLY {num_questions} multiple-choice questions.

Difficulty: {difficulty}
Sport: {sport}

Historical Facts:
{history}

Latest News:
{news}

Rules:

- Return EXACTLY {num_questions} questions.
- Each question must contain exactly 4 options.
- Only ONE answer is correct.
- The answer MUST exactly match one option.
- Do NOT repeat questions.
- Do NOT explain anything.
- Do NOT use markdown.

Return ONLY valid JSON.

Format:

{{
  "questions":[
    {{
      "question":"Question",
      "options":[
        "A",
        "B",
        "C",
        "D"
      ],
      "answer":"A"
    }}
  ]
}}
"""

    try:

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        text = response.choices[0].message.content

        print("\n========== GROQ RESPONSE ==========")
        print(text)
        print("===================================\n")

        data = json.loads(extract_json(text))

        quiz = normalize_quiz(data)

    except Exception as e:
        print(e)
        return []

    cleaned = []

    for q in quiz:

        if not isinstance(q, dict):
            continue

        question = q.get("question", "").strip()

        options = q.get("options", [])

        answer = q.get("answer", "").strip()

        if not question:
            continue

        if not isinstance(options, list):
            continue

        cleaned.append(
            {
                "question": question,
                "options": [str(x).strip() for x in options],
                "answer": answer,
            }
        )

    return cleaned[:num_questions]