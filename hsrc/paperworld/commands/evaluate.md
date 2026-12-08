# `evaluate.py`

The `/evaluate` command: make, edit or clear `EVALUATION.md` of papers.

- `/evaluate <ids | all>` evaluates the papers that have a summary and no evaluation.
- The evaluation compares the summary with the criteria of `IDEA.md`.

## Module

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `evaluation_path` | public | Path | Return the path of the `EVALUATION.md` of a paper |
| `load_evaluation` | public | dict \| None | Read the `EVALUATION.md` of a paper, or return None |
| `input_hash` | public | str \| None | Return the hash of `IDEA.md` and the summary of a paper, or None |
| `evaluate_one` | public | None | Make, edit or clear the evaluation of one paper |
| `run` | public | None | Run the `/evaluate` command |

### `evaluation_path`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `paper_id` | str | Id of the paper | - |

#### Instructions

1. Return the path of `EVALUATION.md` in the paper folder.

### `load_evaluation`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `paper_id` | str | Id of the paper | - |

#### Instructions

1. Return the data from `read_document` with `evaluation_path` and the kind `evaluation`.

### `input_hash`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `paper_id` | str | Id of the paper | - |

#### Instructions

1. If `IDEA.md` or the summary of the paper does not exist, return None.
2. Return `hash_text` of the text of `IDEA.md` and the text of the summary.

### `evaluate_one`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `paper` | dict | Paper from the store | - |
| `idea` | dict | Idea data | - |
| `mode` | str | `create`, `edit` or `clear` | - |
| `instruction` | str \| None | Change request, for `edit` | - |

#### Instructions

1. Read the summary with `paperworld.commands.extract.load_summary`. @GUARD(the summary exists, `UsageError`: run `/extract` first).
2. Make the inputs from the text of `IDEA.md` and the text of the summary.
3. @PRODUCE_DOCUMENT(evaluation, `mode`, `evaluation_path`, inputs, `paperworld.formats.evaluation.check` with the criterion ids of `idea`, `paperworld.formats.evaluation.merge` with the paper id and the summary title), with `input_hash`.
4. Show the verdict and the score.

### `run`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Paper selection, then the mode words | - |

#### Instructions

1. @GUARD(there is a paper selection, `UsageError`).
2. Read the idea with `paperworld.commands.idea.load_idea`. @GUARD(the idea exists, `UsageError`: run `/idea` first).
3. Get the papers with `paperworld.commands.library.select_papers`, and the mode with `parse_mode` from the other arguments.
4. If the mode is `create`, @GUARD(there are no other words, `UsageError`).
5. If the mode is not `create`, @GUARD(one paper is selected, `UsageError`).
6. For each paper:
   1. If the mode is `create` and the evaluation exists, show that the paper is skipped.
   2. Otherwise, run `evaluate_one`. If a `PaperWorldError` occurs and more than one paper is selected, show the error and continue.
