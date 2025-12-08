from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional, Union

from openpyxl import load_workbook

from .models import AnswerOption, Question


PathLike = Union[str, Path]


def default_template_path() -> Path:
    """
    Return the default path to the Kahoot Excel template within this repository.

    This assumes the following layout when installed in editable mode:
    - repo_root/
        - kahoot/KahootQuizTemplate.xlsx
        - src/kahoot_generator/...
    """
    return Path(__file__).resolve().parents[2] / "kahoot" / "KahootQuizTemplate.xlsx"


def generate_quiz_xlsx(
    questions: Iterable[Question],
    output_path: PathLike,
    template_path: Optional[PathLike] = None,
) -> Path:
    """
    Generate a Kahoot quiz XLSX file based on the official template.

    The function:
    - loads the Kahoot template workbook
    - fills rows starting at row 9 with the provided questions
      (matching the template's layout)
    - writes the resulting workbook to ``output_path``.

    Columns:
    - B: Question text
    - C-F: Answer options 1–4
    - G: Time limit (seconds)
    - H: Correct answer indices, comma-separated (e.g. ``\"2\"`` or ``\"1,3\"``)
    """
    if template_path is None:
        template_path = default_template_path()

    template_path = Path(template_path)
    if not template_path.is_file():
        raise FileNotFoundError(f"Kahoot template not found at: {template_path}")

    workbook = load_workbook(template_path)
    worksheet = workbook.active

    start_row = 9

    for index, question in enumerate(questions):
        row = start_row + index

        # Question text
        worksheet[f"B{row}"] = question.text

        # Answer options (up to 4)
        for option_index in range(4):
            column_letter = chr(ord("C") + option_index)
            cell_ref = f"{column_letter}{row}"

            try:
                option: AnswerOption = question.answers[option_index]
            except IndexError:
                worksheet[cell_ref] = None
            else:
                worksheet[cell_ref] = option.text

        # Time limit in seconds
        worksheet[f"G{row}"] = question.time_limit

        # Correct answers: use 1-based indices, comma-separated
        correct_indices = [
            str(i + 1)
            for i, option in enumerate(question.answers)
            if option.is_correct
        ]
        worksheet[f"H{row}"] = ",".join(correct_indices) if correct_indices else None

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output_path)

    return output_path

