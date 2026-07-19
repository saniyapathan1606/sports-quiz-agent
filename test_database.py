from src.database import search_database

results = search_database(
    sport="Cricket",
    query="history of cricket"
)

print(results)