from __future__ import annotations

from pathlib import Path

import openpyxl

from kahoot_generator import AnswerOption, Question, generate_quiz_xlsx


def test_generate_quiz_xlsx_writes_questions(tmp_path: Path) -> None:
    template = Path("kahoot") / "KahootQuizTemplate.xlsx"
    assert template.is_file(), "Expected Kahoot template to exist for tests."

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
            text="Select even numbers",
            answers=[
                AnswerOption("1"),
                AnswerOption("2", is_correct=True),
                AnswerOption("3"),
                AnswerOption("4", is_correct=True),
            ],
            time_limit=30,
        ),
    ]

    output = tmp_path / "quiz.xlsx"
    generate_quiz_xlsx(questions, output_path=output, template_path=template)

    assert output.is_file()

    workbook = openpyxl.load_workbook(output)
    worksheet = workbook.active

    # First question should be on row 9.
    assert worksheet["B9"].value == "What is 2 + 2?"
    assert worksheet["C9"].value == "3"
    assert worksheet["D9"].value == "4"
    assert worksheet["E9"].value == "5"
    assert worksheet["F9"].value == "22"
    assert worksheet["G9"].value == 20
    assert worksheet["H9"].value == "2"

    # Second question should be on row 10.
    assert worksheet["B10"].value == "Select even numbers"
    assert worksheet["C10"].value == "1"
    assert worksheet["D10"].value == "2"
    assert worksheet["E10"].value == "3"
    assert worksheet["F10"].value == "4"
    assert worksheet["G10"].value == 30
    assert worksheet["H10"].value in {"2,4", "4,2"}

    # Template header row should be preserved.
    assert worksheet["B8"].value == "Question - max 120 characters"

