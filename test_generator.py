from src.generator import generate_quiz

quiz = generate_quiz(
    sport="Cricket",
    difficulty="Easy",
    num_questions=3
)

# Convert dict values to a list if needed
if isinstance(quiz, dict):
    quiz = list(quiz.values())

for i, q in enumerate(quiz, 1):

    print("=" * 60)
    print(f"Question {i}")
    print(q["question"])

    print("\nOptions:")

    for option in q["options"]:
        print("-", option)

    print("\nAnswer:", q["answer"])