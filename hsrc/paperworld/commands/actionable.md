# `actionable.py`

The `/actionable` command: make, edit or clear `ACTIONS.md`.

- Use the papers with the verdict `adopt` or `maybe` as sources.
- List the other evaluated papers in `Not used`.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `SOURCE_VERDICTS` | tuple[str, ...] | Verdicts of the source papers | `("adopt", "maybe")` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `actions_path` | public | Path | Return the path of `ACTIONS.md` |
| `collect` | public | list[tuple[dict, dict]] | Return each paper that has an evaluation, with the evaluation |
| `input_hash` | public | str | Return the hash of `IDEA.md` and of all summaries and evaluations of the evaluated papers |
| `run` | public | None | Run the `/actionable` command |

### `actions_path`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return the path of `ACTIONS.md` in the project folder.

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

### `input_hash`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return `hash_text` of the text of `IDEA.md`, then the summary text and the evaluation text of each paper from `collect`.

### `run`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Mode words | - |

#### Instructions

1. Get the project and the mode. @GUARD(the mode is not `create` with a text, `UsageError`).
2. Read the idea. @GUARD(the idea exists, `UsageError`: run `/idea` first).
3. Get the evaluated papers with `collect`. Set the source ids to the ids with a verdict in `SOURCE_VERDICTS`.
4. @GUARD(there is a source id, `UsageError`: evaluate papers first).
5. Make the inputs: the text of `IDEA.md`, the summary and the evaluation of each source paper, and the ids of the skipped papers.
6. @PRODUCE_DOCUMENT(actions, mode, `actions_path`, inputs, `paperworld.formats.actions.check` with the criterion ids, the source ids and all evaluated ids, `paperworld.formats.actions.merge` with the idea title), with `input_hash`.
7. Show the number of actions.
