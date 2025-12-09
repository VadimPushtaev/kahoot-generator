from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable, List

from kahoot_generator import AnswerOption, Question, generate_quiz_xlsx


CSV_REQUIRED_COLUMNS = {"question", "answer1", "answer2", "answer3", "answer4"}


def parse_bool(value: str | None) -> bool:
    if value is None:
        return False

    normalized = value.strip().lower()
    if not normalized:
        return False

    return normalized in {"1", "true", "yes", "y"}


def read_questions_from_csv(csv_path: Path) -> List[Question]:
    """
    Read questions from a CSV file and convert them into Question objects.

    Expected CSV header (columns):
    - question:    The question text (required).
    - answer1:     Text for answer option 1 (required).
    - answer1_correct: "true"/"false", "1"/"0", "yes"/"no" (optional).
    - answer2:     Text for answer option 2 (required).
    - answer2_correct: same semantics as answer1_correct (optional).
    - answer3:     Text for answer option 3 (required).
    - answer3_correct: same semantics (optional).
    - answer4:     Text for answer option 4 (required).
    - answer4_correct: same semantics (optional).
    - time_limit:  Optional integer time limit per question.

    Notes:
    - Exactly four answers are required per question (answer1–answer4).
    - All four answers must be non-empty.
    - At least one answer must be marked correct.

    See docs/csv-format.md for a more detailed specification and examples.
    """
    questions: List[Question] = []

    with csv_path.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)

        if reader.fieldnames is None:
            raise ValueError("CSV file must have a header row.")

        header = {name.strip() for name in reader.fieldnames if name is not None}
        missing = CSV_REQUIRED_COLUMNS - header
        if missing:
            raise ValueError(
                f"CSV is missing required columns: {sorted(missing)}. "
                "Required columns are: 'question', 'answer1', 'answer2', "
                "'answer3', 'answer4'."
            )

        for row in reader:
            line_num = reader.line_num

            question_text = (row.get("question") or "").strip()
            if not question_text:
                raise ValueError(f"Row {line_num}: 'question' must not be empty.")

            answers: List[AnswerOption] = []
            for index in range(1, 5):
                text_key = f"answer{index}"
                correct_key = f"answer{index}_correct"

                text = (row.get(text_key) or "").strip()
                if not text:
                    raise ValueError(
                        f"Row {line_num}: '{text_key}' must not be empty "
                        "when exactly four answers are required."
                    )

                is_correct = parse_bool(row.get(correct_key))
                answers.append(AnswerOption(text=text, is_correct=is_correct))

            time_limit_str = (row.get("time_limit") or "").strip()
            if time_limit_str:
                try:
                    time_limit = int(time_limit_str)
                except ValueError as exc:
                    raise ValueError(
                        f"Row {line_num}: invalid time_limit '{time_limit_str}'. "
                        "Expected an integer."
                    ) from exc
            else:
                time_limit = 20

            try:
                question = Question(
                    text=question_text,
                    answers=answers,
                    time_limit=time_limit,
                )
            except ValueError as exc:
                raise ValueError(f"Row {line_num}: {exc}") from exc

            questions.append(question)

    return questions


def generate_from_csv(
    csv_path: Path,
    output_path: Path,
    template_path: Path | None = None,
) -> Path:
    questions = read_questions_from_csv(csv_path)
    return generate_quiz_xlsx(
        questions=questions,
        output_path=output_path,
        template_path=template_path,
    )


def _infer_output_path(input_path: Path) -> Path:
    if input_path.suffix.lower() == ".csv":
        return input_path.with_suffix(".xlsx")

    return input_path.with_name(f"{input_path.name}.xlsx")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Convert a CSV file with questions into a Kahoot-compatible XLSX "
            "using the Kahoot template."
        )
    )
    parser.add_argument(
        "csv_path",
        type=Path,
        help="Path to the input CSV file.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        dest="output_path",
        help=(
            "Path to the output XLSX file. "
            "Defaults to the CSV name with a .xlsx extension."
        ),
    )
    parser.add_argument(
        "-t",
        "--template",
        type=Path,
        dest="template_path",
        help=(
            "Optional path to a custom Kahoot template XLSX. "
            "If omitted, the default template bundled with the package is used."
        ),
    )

    return parser


def main(argv: Iterable[str] | None = None) -> None:
    parser = build_arg_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    csv_path: Path = args.csv_path
    output_path: Path = args.output_path or _infer_output_path(csv_path)
    template_path: Path | None = args.template_path

    generated = generate_from_csv(
        csv_path=csv_path,
        output_path=output_path,
        template_path=template_path,
    )
    print(f"Generated Kahoot quiz at: {generated.resolve()}")


if __name__ == "__main__":
    main()
