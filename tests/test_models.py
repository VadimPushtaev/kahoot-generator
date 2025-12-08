from __future__ import annotations

import pytest

from kahoot_generator.models import ALLOWED_TIME_LIMITS, AnswerOption, Question


def test_question_requires_non_empty_text() -> None:
    with pytest.raises(ValueError):
        Question(text="", answers=[AnswerOption("a"), AnswerOption("b", True)])


def test_question_requires_at_least_two_answers() -> None:
    with pytest.raises(ValueError):
        Question(text="Q", answers=[AnswerOption("only", True)])


def test_question_requires_at_most_four_answers() -> None:
    answers = [
        AnswerOption("a"),
        AnswerOption("b"),
        AnswerOption("c"),
        AnswerOption("d"),
        AnswerOption("e"),
    ]
    with pytest.raises(ValueError):
        Question(text="Q", answers=answers)


def test_question_requires_at_least_one_correct_answer() -> None:
    answers = [AnswerOption("a"), AnswerOption("b")]
    with pytest.raises(ValueError):
        Question(text="Q", answers=answers)


def test_question_time_limit_must_be_allowed() -> None:
    answers = [AnswerOption("a", True), AnswerOption("b")]
    with pytest.raises(ValueError):
        Question(text="Q", answers=answers, time_limit=999)

    Question(text="Q", answers=answers, time_limit=ALLOWED_TIME_LIMITS[0])

