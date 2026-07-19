import json
from openai import OpenAI

from src.config import OPENAI_API_KEY
from src.database import search_database
from src.search import get_live_news

client = OpenAI(api_key=OPENAI_API_KEY)


def generate_quiz(sport="Cricket", difficulty="Easy", num_questions=5):
    history = search_database(sport, sport)
    news = get_live_news(sport)

    prompt = f"""
You are a sports quiz generator.

Historical Context:
{history}

Latest News:
{news}

Generate {num_questions} {difficulty} multiple-choice questions.

Return ONLY valid JSON.

Format:

[
 {{
   "question":"...",
   "options":["A","B","C","D"],
   "answer":"..."
 }}
]
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You generate sports quizzes."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7
    )

    return json.loads(response.choices[0].message.content)