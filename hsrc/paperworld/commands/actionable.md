# `actionable.py`

The `/actionable` command: make, edit, clear and show `ACTIONS.md`.

- Use the papers with the verdict `adopt` or `maybe` as sources.
- When the setting `actionable.min_score` has a value, a source paper must also have a score of that value or more.
- List the other evaluated papers in `Not used`, with the reason.
- `/actionable show` shows the actions as a card.
- Each write updates the metadata of `ACTIONS.md`. `/actionable clear` keeps the time of creation and adds to the tokens.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `SOURCE_VERDICTS` | tuple[str, ...] | Verdicts of the source papers | `("adopt", "maybe")` |
| `TASK` | str | Task of the model requests, for the model setting | `"actionable"` |
| `THRESHOLD_KEY` | str | Setting of the lowest score of a source paper | `"actionable.min_score"` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `actions_path` | public | Path | Return the path of `ACTIONS.md` |
| `load_actions` | public | dict \| None | Read `ACTIONS.md`, or return None |
| `collect` | public | list[tuple[dict, dict]] | Return each paper that has an evaluation, with the evaluation |
| `select_sources` | public | tuple[list[tuple[dict, dict]], list[tuple[str, str]]] | Divide the evaluated papers into source papers and papers that are not used |
| `no_sources_message` | public | str | Write the message for no source papers |
| `below_threshold_message` | public | str \| None | Write the message for the papers with a score below the threshold, or None |
| `input_hash` | public | str | Return the hash of `IDEA.md` and of all summaries and evaluations of the evaluated papers |
| `actions_card` | public | str | Write action data as a card for the terminal |
| `run` | public | None | Run the `/actionable` command |
| `show_actions` | public | None | Show `ACTIONS.md` as a card |

### `actions_path`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return the path of `ACTIONS.md` in the project folder.

### `load_actions`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return the data from `read_document` with `actions_path` and the kind `actions`.

### `collect`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. For each paper of `Store.list_papers`:
   1. Read the evaluation with `paperworld.commands.evaluate.load_evaluation`.
   2. If the evaluation exists, add the paper and the evaluation to the result.
2. Return the result.

### `select_sources`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `evaluated` | list[tuple[dict, dict]] | Papers with their evaluations, from `collect` | - |
| `min_score` | int \| None | Lowest score of a source paper, or None for no threshold | - |

#### Instructions

1. For each paper and evaluation in `evaluated`:
   1. If the verdict is not in `SOURCE_VERDICTS`, add the paper id and the reason `the verdict is <verdict>` to the papers that are not used.
   2. Else, if `min_score` is not None and the score is less than `min_score`, add the paper id and the reason `the score <score> is below the threshold <min_score>` to the papers that are not used.
   3. Else, add the paper and the evaluation to the source papers.
2. Return the source papers and the papers that are not used.

### `no_sources_message`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `min_score` | int \| None | Lowest score of a source paper, or None | - |
| `key` | str | Setting of the threshold | - |

#### Instructions

1. If `min_score` is None, return `No paper has the verdict adopt or maybe. Run /evaluate first.`.
2. Return `No paper with the verdict adopt or maybe has a score of <min_score> or more. Lower <key> or remove it with /unset.`.

### `below_threshold_message`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `evaluated` | list[tuple[dict, dict]] | Papers with their evaluations, from `collect` | - |
| `min_score` | int \| None | Lowest score of a source paper, or None | - |

#### Instructions

1. If `min_score` is None, return None.
2. Count the papers with a verdict in `SOURCE_VERDICTS` and a score less than `min_score`. If the count is 0, return None.
3. Return `<count> paper(s) with a score below <min_score> is (are) not used.`.

### `input_hash`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return `hash_text` of the text of `IDEA.md`, then the summary text and the evaluation text of each paper from `collect`.

### `actions_card`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Action data, with `metadata` | - |
| `width` | int | Width of the card, in characters | - |
| `color` | bool | True to add terminal colors | - |

#### Instructions

1. Make the header:
   1. `paperworld.formats.actions.TITLE`.
   2. `Format v<version> · <models> · <tokens> tokens`, with a comma between each group of three digits of the tokens.
   3. `Created <created> · Updated <updated>`.
2. Make the sections, in this order:
   1. `Synthesis`: each `<finding> [<sources>]`, with the marker `• `.
   2. `Action Space`: for each action, the title with the action id as the marker. Then, with spaces as the marker, `Priority <priority> · Effort <effort> · Criteria <criteria>`, `Sources: <sources>`, `Why: <why>`, `How: <how>` and `Comment: <comment>`. Put an empty line between two actions.
   3. `Conflicts`: each item with the marker `• `.
   4. `Not used`: each `<paper id>: <reason>`, with the marker `• `.
   5. An empty list gives the text `None.`.
3. Make the footer: the number of actions, then the number of actions with each priority in `paperworld.formats.actions.PRIORITIES`.
4. Return the card from `paperworld.textui.format_card` with the header, the sections, the footer, `width` and `color`.

### `run`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Mode words | - |

#### Instructions

1. Get the project. If the first argument is `show`, run `show_actions` with the other arguments, and stop.
2. Get the mode. @GUARD(the mode is not `create` with a text, `UsageError`).
3. Read the idea. @GUARD(the idea exists, `UsageError`: run `/idea` first).
4. Get the evaluated papers with `collect`, and the threshold from `Settings.get_score` with `THRESHOLD_KEY`.
5. Get the source papers and the papers that are not used from `select_sources`.
6. @GUARD(there is a source paper, `UsageError` with `no_sources_message`).
7. Make the inputs: the text of `IDEA.md`, the summary and the evaluation of each source paper, and each paper that is not used with its reason.
8. Get the old data with `load_actions`, and the first call with `Store.last_llm_call`.
9. Get the data from `produce` with `actions`, the mode, `actions_path`, the inputs, `paperworld.formats.actions.check` with the criterion ids, the source ids and all evaluated ids, and the change request for `edit`.
10. Set the `metadata` of the data from `make_metadata` with `TASK`, the metadata of the old data or None, the first call and `paperworld.formats.actions.FORMAT_VERSION`.
11. Write the data to `actions_path` with `write_document`, with `input_hash`.
12. Show the number of actions.
13. Show the message from `below_threshold_message`, when there is one.

### `show_actions`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Other arguments of `/actionable show` | - |

#### Instructions

1. @GUARD(`args` is empty, `UsageError`: `show` takes no other words).
2. Get the data with `load_actions`. @GUARD(the data is not None, `UsageError`: `ACTIONS.md` does not exist yet; make it with `/actionable`).
3. Show the card from `actions_card`, with `paperworld.textui.card_width` and `paperworld.banner.use_color`.
