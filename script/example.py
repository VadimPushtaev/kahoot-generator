from pathlib import Path

from kahoot_generator import AnswerOption, Question, generate_quiz_xlsx


def main() -> None:
    questions = [
        Question(
            text="What is 2 + 2?",
            answers=[
                AnswerOption("3"),
                AnswerOption("4", is_correct=True),
                AnswerOption("5"),
                AnswerOption("22"),
            ],
            time_limit=20,
        ),
        Question(
            text="What is the capital of France?",
            answers=[
                AnswerOption("Berlin"),
                AnswerOption("Madrid"),
                AnswerOption("Paris", is_correct=True),
                AnswerOption("Rome"),
            ],
            time_limit=20,
        ),
    ]

    output_path = Path("db") / "example.xlsx"
    generated_path = generate_quiz_xlsx(questions, output_path)
    print(f"Generated Kahoot quiz at: {generated_path.resolve()}")


if __name__ == "__main__":
    main()

