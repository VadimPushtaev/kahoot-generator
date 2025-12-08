# Kahoot Generator

This project will provide:
- Scripts and prompts to generate Kahoot quizzes.
- A database of some ready-made Kahoots.

## Python module

This repository includes a small Python package that can generate Kahoot-compatible XLSX files based on the official template in `kahoot/KahootQuizTemplate.xlsx`.

The project uses Poetry and a `src/` layout:

- Package code: `src/kahoot_generator`
- Tests: `tests`

### Setup

```bash
poetry install
```

### Example usage

```python
from pathlib import Path

from kahoot_generator import AnswerOption, Question, generate_quiz_xlsx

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
]

output_path = Path("output") / "math_quiz.xlsx"
generate_quiz_xlsx(questions, output_path)
```

By default, the generator looks for the template at `kahoot/KahootQuizTemplate.xlsx` relative to the repository root. You can override this by passing a custom `template_path` to `generate_quiz_xlsx`.

### Running tests

```bash
poetry run pytest
```

