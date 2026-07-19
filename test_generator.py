from src.generator import generate_quiz

quiz = generate_quiz(
    sport="Cricket",
    difficulty="Easy",
    num_questions=3
)

for i, q in enumerate(quiz, 1):
    print(f"\nQuestion {i}")
    print(q["question"])

    for option in q["options"]:
        print("-", option)

    print("Answer:", q["answer"])