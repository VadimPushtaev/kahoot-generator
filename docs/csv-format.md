# CSV Format for Kahoot Generator

This document describes the CSV format expected by `script/csv_to_kahoot.py` to
generate Kahoot-compatible XLSX files.

## Overview

- One row in the CSV corresponds to one Kahoot question.
- Each question must have **exactly 4 answer options**.
- All four answer texts must be non-empty.
- At least one answer must be marked as correct.

The script converts each row into a `Question`/`AnswerOption` pair and passes it
to `generate_quiz_xlsx` from the `kahoot_generator` package.

## Required header

The CSV **must** start with a header row that includes the following columns:

- `question`
- `answer1`
- `answer2`
- `answer3`
- `answer4`

These columns are mandatory. The script will fail fast if any of them are
missing from the header.

### Optional columns

The following columns are optional but recommended:

- `answer1_correct`
- `answer2_correct`
- `answer3_correct`
- `answer4_correct`
- `time_limit`

## Column semantics

### `question`

- Type: string
- Required: yes
- Rules:
  - Must not be empty.

### `answer1`–`answer4`

- Type: string
- Required: yes (all four)
- Rules:
  - All four answer texts must be present and non-empty.
  - The order of answers is preserved in the generated Kahoot file.

### `answerX_correct` flags

For each answer `answer1`–`answer4`, you can optionally provide a corresponding
`answerX_correct` column that indicates whether the answer is correct.

- Type: boolean (interpreted from string)
- Required: no
- Accepted truthy values (case-insensitive):
  - `1`
  - `true`
  - `yes`
  - `y`
- Any other value (including empty) is treated as **false**.

At least one of the four answers must be marked as correct; otherwise, the
question will be rejected.

### `time_limit`

- Type: integer
- Required: no
- Default: `20` seconds if omitted or empty.
- Rules:
  - If provided, must parse as an integer.
  - The underlying `Question` model may enforce additional constraints on
    allowed time limits; if so, violations will be reported with a clear error
    message including the row number.

## Error handling

When the script encounters invalid data, it raises a `ValueError` that includes
the CSV row number (1-based) and a human-readable message. Examples:

- Missing required header:
  - `CSV is missing required columns: ['answer3'] ...`
- Empty required field:
  - `Row 5: 'answer4' must not be empty when exactly four answers are required.`
- Invalid `time_limit`:
  - `Row 3: invalid time_limit 'abc'. Expected an integer.`

Fix the indicated issue in your CSV and re-run the script.

## Minimal example

```csv
question,answer1,answer1_correct,answer2,answer2_correct,answer3,answer3_correct,answer4,answer4_correct,time_limit
What is 2+2?,3,,4,yes,5,,22,,20
Capital of France?,Berlin,,Madrid,,Paris,yes,Rome,,30
```

You can then run:

```bash
poetry run python script/csv_to_kahoot.py path/to/questions.csv -o db/quiz.xlsx
```

