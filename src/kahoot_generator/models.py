from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Sequence


ALLOWED_TIME_LIMITS: Sequence[int] = (5, 10, 20, 30, 60, 90, 120, 240)


@dataclass
class AnswerOption:
    text: str
    is_correct: bool = False


@dataclass
class Question:
    text: str
    answers: List[AnswerOption] = field(default_factory=list)
    time_limit: int = 20

    def __post_init__(self) -> None:
        if not self.text:
            raise ValueError("Question text must not be empty.")

        if len(self.answers) < 2:
            raise ValueError("Question must have at least two answer options.")

        if len(self.answers) > 4:
            raise ValueError("Question must have at most four answer options.")

        if not any(option.is_correct for option in self.answers):
            raise ValueError("Question must have at least one correct answer.")

        if self.time_limit not in ALLOWED_TIME_LIMITS:
            raise ValueError(f"time_limit must be one of {list(ALLOWED_TIME_LIMITS)}.")

