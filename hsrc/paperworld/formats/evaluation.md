# `evaluation.py`

The format of `EVALUATION.md`.

- The model gives the keys of `SCHEMA`. The code adds `paper_id` and `title`.
- The verdict is `adopt`, `maybe` or `skip`. The score is a whole number from 0 to 10.
- The criteria table has one row for each criterion of `IDEA.md`, in the same order. The fit is 0, 1 or 2.

```markdown
---
paper_id: arxiv-2401.12345
verdict: adopt
score: 8
---

# Evaluation: <title>

## Verdict

<paragraph>

## Criteria

| Criterion | Fit (0-2) | Reason |
| --- | --- | --- |
| C1 | 2 | <reason> |

## Strengths for this idea

- <item>

## Risks and gaps

- <item>

## What to take

- <item>
```

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `FILE_NAME` | str | File name of the document | `"EVALUATION.md"` |
| `VERDICTS` | tuple[str, ...] | Possible verdicts | `("adopt", "maybe", "skip")` |
| `SECTIONS` | list[str] | `##` sections, in order | `["Verdict", "Criteria", "Strengths for this idea", "Risks and gaps", "What to take"]` |
| `HEADERS` | list[str] | Column names of the criteria table | `["Criterion", "Fit (0-2)", "Reason"]` |
| `SCHEMA` | dict | JSON schema of the model answer: `verdict`, `score`, `verdict_text`, `criteria`, `strengths`, `risks`, `take` | - |
| `FULL_SCHEMA` | dict | JSON schema of the full data: `paper_id`, `title` and the keys of `SCHEMA` | - |
| `META_KEYS` | list[str] | Front matter keys, in order | `["paper_id", "verdict", "score"]` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `merge` | public | dict | Add the paper id and the title to the model answer |
| `check` | public | list[str] | Return the errors of evaluation data |
| `render` | public | str | Write evaluation data as `EVALUATION.md` text |
| `parse` | public | dict | Read `EVALUATION.md` text into evaluation data |

### `merge`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Model answer | - |
| `paper_id` | str | Id of the paper | - |
| `title` | str | Title of the paper | - |

#### Instructions

1. Return the full data with `paper_id` and `title` first, in the order of `FULL_SCHEMA`.

### `check`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Full evaluation data | - |
| `criteria_ids` | list[str] \| None | Criterion ids of `IDEA.md`, or None to skip the check | `None` |

#### Instructions

1. Get the errors from `check_schema` with `FULL_SCHEMA`. If there are errors, return them.
2. Add an error when a criterion id is in the table more than one time.
3. If `criteria_ids` is not None, add an error when the criterion ids of the table are not equal to `criteria_ids`, in order.
4. Return the errors.

### `render`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Full evaluation data | - |

#### Instructions

1. Write the body with the template above.
2. Return the body with the front matter `paper_id`, `verdict` and `score`.

### `parse`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | `EVALUATION.md` text | - |

#### Instructions

1. @STRICT_PARSE(`text`, `FILE_NAME`):
   1. If the front matter keys are not `META_KEYS`, in order, raise `ValueError`. Read the values.
   2. Read the title with `parse_title` and the prefix `Evaluation: `.
   3. Read the sections with `expect_sections` and `SECTIONS`.
   4. Read `Verdict` as a paragraph, and the other text sections as bullet lists.
   5. Read the `Criteria` table with `parse_table` and `HEADERS`. Change each fit to a whole number. If a fit is not a number, raise `ValueError`.
