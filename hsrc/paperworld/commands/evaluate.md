# `evaluate.py`

The `/evaluate` command: make, edit, clear and show `EVALUATION.md` of papers.

- `/evaluate <ids | all>` evaluates the papers that have a summary and no evaluation.
- The evaluation compares the summary with the criteria of `IDEA.md`.
- `/evaluate <ids | all> show` shows the evaluations as cards.
- Each write updates the metadata of `EVALUATION.md`. `/evaluate <id> clear` keeps the time of creation and adds to the tokens.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `TASK` | str | Task of the model requests, for the model setting | `"evaluate"` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `evaluation_path` | public | Path | Return the path of the `EVALUATION.md` of a paper |
| `load_evaluation` | public | dict \| None | Read the `EVALUATION.md` of a paper, or return None |
| `input_hash` | public | str \| None | Return the hash of `IDEA.md` and the summary of a paper, or None |
| `evaluate_one` | public | None | Make, edit or clear the evaluation of one paper |
| `evaluation_card` | public | str | Write evaluation data as a card for the terminal |
| `run` | public | None | Run the `/evaluate` command |
| `show_evaluations` | public | None | Show the evaluations of papers as cards |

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
3. Get the old data with `load_evaluation`, and the first call with `Store.last_llm_call`.
4. Get the data from `produce` with `evaluation`, `mode`, `evaluation_path`, the inputs, `paperworld.formats.evaluation.check` with the criterion ids of `idea`, `paperworld.formats.evaluation.merge` with the paper id and the summary title, and `instruction`.
5. Set the `metadata` of the data from `make_metadata` with `TASK`, the metadata of the old data or None, the first call and `paperworld.formats.evaluation.FORMAT_VERSION`.
6. Write the data to `evaluation_path` with `write_document`, with `input_hash`.
7. Show the verdict and the score.

### `evaluation_card`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Evaluation data, with `metadata` | - |
| `width` | int | Width of the card, in characters | - |
| `color` | bool | True to add terminal colors | - |

#### Instructions

1. Make the header:
   1. `Evaluation: <title>`.
   2. `Verdict <verdict> · Score <score>/10`.
   3. `<paper id> · Format v<version> · <models> · <tokens> tokens`, with a comma between each group of three digits of the tokens.
   4. `Created <created> · Updated <updated>`.
2. Make the sections, in this order:
   1. `Verdict`: the paragraph, with no marker.
   2. `Criteria`: each `Fit <fit>/2: <reason>`, with the criterion id and two spaces as the marker.
   3. `Strengths for this idea`, `Risks and gaps` and `What to take`: each item with the marker `• `.
   4. An empty list gives the text `None.`.
3. Make the footer: `Criteria fit: <sum of the fits>/<2 × number of criteria>.`
4. Return the card from `paperworld.textui.format_card` with the header, the sections, the footer, `width` and `color`.

### `run`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Paper selection, then the mode words | - |

#### Instructions

1. @GUARD(there is a paper selection, `UsageError`).
2. Get the papers with `paperworld.commands.library.select_papers`.
3. If the second argument is `show`, run `show_evaluations` with the papers and the other arguments, and stop.
4. Read the idea with `paperworld.commands.idea.load_idea`. @GUARD(the idea exists, `UsageError`: run `/idea` first).
5. Get the mode with `parse_mode` from the other arguments.
6. If the mode is `create`, @GUARD(there are no other words, `UsageError`).
7. If the mode is not `create`, @GUARD(one paper is selected, `UsageError`).
8. For each paper:
   1. If the mode is `create` and the evaluation exists, show that the paper is skipped.
   2. Otherwise, run `evaluate_one`. If a `PaperWorldError` occurs and more than one paper is selected, show the error and continue.

### `show_evaluations`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `papers` | list[dict] | Selected papers | - |
| `args` | list[str] | Words after `show` | - |

#### Instructions

1. @GUARD(`args` is empty, `UsageError`: `show` takes no other words).
2. For each paper:
   1. Read the evaluation with `load_evaluation`.
   2. If there is no evaluation and only one paper is selected, raise `UsageError`: the paper has no evaluation yet; make it with `/evaluate <id>`.
   3. If there is no evaluation, tell the user that the paper has no evaluation, and go to the next paper.
   4. Show the card from `evaluation_card`, with `paperworld.textui.card_width` and `paperworld.banner.use_color`.
