import os
from dotenv import load_dotenv

load_dotenv()

# Groq
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ChromaDB
CHROMA_DB_PATH = "chroma_db"
COLLECTION_NAME = "sports_facts"