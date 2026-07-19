import json
import chromadb

from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

from src.config import CHROMA_DB_PATH
from src.config import COLLECTION_NAME


embedding = DefaultEmbeddingFunction()

client = chromadb.PersistentClient(
    path=CHROMA_DB_PATH
)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    embedding_function=embedding
)


def populate_database():

    if collection.count() > 0:
        print("Database already populated.")
        return

    with open(
        "data/sports_facts.json",
        "r",
        encoding="utf-8"
    ) as file:

        facts = json.load(file)

    documents = []
    metadatas = []
    ids = []

    for i, item in enumerate(facts):

        documents.append(item["fact"])

        metadatas.append(
            {
                "sport": item["sport"]
            }
        )

        ids.append(f"doc_{i}")

    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )

    print("Database populated successfully.")


def search_database(
    sport,
    query,
    n_results=3
):

    results = collection.query(

        query_texts=[query],

        where={"sport": sport},

        n_results=n_results

    )

    return results["documents"][0]