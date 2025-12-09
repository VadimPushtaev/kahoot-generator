from __future__ import annotations

import argparse
import csv
import random
import sys
from pathlib import Path
from typing import Iterable, List, TextIO


def _normalize_header_row(row: List[str]) -> List[str]:
    return [(cell or "").strip().lower() for cell in row]


HEADER_COLUMNS: List[str] = [
    "question",
    "answer1",
    "answer1_correct",
    "answer2",
    "answer2_correct",
    "answer3",
    "answer3_correct",
    "answer4",
    "answer4_correct",
    "time_limit",
]


def _is_header_row(row: List[str]) -> bool:
    normalized = _normalize_header_row(row)
    return normalized[: len(HEADER_COLUMNS)] == HEADER_COLUMNS


def shuffle_answers_in_row(row: List[str]) -> List[str]:
    """
    Shuffle the four answers in a single CSV row while preserving which
    answers are marked as correct.

    Expected format (no header required, fixed column order):
    0: question
    1: answer1
    2: answer1_correct
    3: answer2
    4: answer2_correct
    5: answer3
    6: answer3_correct
    7: answer4
    8: answer4_correct
    9: time_limit
    """
    # Pad to at least the expected number of columns.
    padded = list(row) + [""] * (len(HEADER_COLUMNS) - len(row))

    question = padded[0]
    time_limit = padded[9] if len(padded) > 9 else ""

    # Collect (answer_text, correct_flag) pairs.
    answer_pairs = []
    for idx in range(4):
        text_idx = 1 + idx * 2
        correct_idx = 2 + idx * 2
        answer_pairs.append((padded[text_idx], padded[correct_idx]))

    random.shuffle(answer_pairs)

    result: List[str] = [question]
    for text, correct_flag in answer_pairs:
        result.append(text)
        result.append(correct_flag)

    result.append(time_limit)

    # Preserve any extra columns beyond the standard 10, if present.
    if len(row) > len(HEADER_COLUMNS):
        result.extend(row[len(HEADER_COLUMNS) :])

    return result


def process_csv(input_stream: TextIO, output_stream: TextIO) -> None:
    reader = csv.reader(input_stream)
    writer = csv.writer(output_stream)

    try:
        first_row = next(reader)
    except StopIteration:
        return

    if _is_header_row(first_row):
        writer.writerow(first_row)
    else:
        writer.writerow(shuffle_answers_in_row(first_row))

    for row in reader:
        writer.writerow(shuffle_answers_in_row(row))


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Shuffle answer options in a Kahoot CSV while preserving which "
            "answers are correct."
        )
    )
    parser.add_argument(
        "csv_path",
        type=str,
        help="Path to the input CSV file, or '-' to read from standard input.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default="-",
        help=(
            "Path to the output CSV file, or '-' to write to standard output "
            "(default)."
        ),
    )
    parser.add_argument(
        "--seed",
        type=int,
        help="Optional random seed for reproducible shuffling.",
    )
    return parser


def main(argv: Iterable[str] | None = None) -> None:
    parser = build_arg_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.seed is not None:
        random.seed(args.seed)

    csv_arg: str = args.csv_path
    output_arg: str = args.output

    # Input stream
    if csv_arg == "-":
        input_stream: TextIO = sys.stdin
    else:
        input_path = Path(csv_arg)
        input_stream = input_path.open(newline="", encoding="utf-8")

    # Output stream
    if output_arg == "-":
        output_stream: TextIO = sys.stdout
    else:
        output_path = Path(output_arg)
        output_stream = output_path.open("w", newline="", encoding="utf-8")

    try:
        process_csv(input_stream, output_stream)
    finally:
        if input_stream is not sys.stdin:
            input_stream.close()
        if output_stream is not sys.stdout:
            output_stream.close()


if __name__ == "__main__":
    main()

