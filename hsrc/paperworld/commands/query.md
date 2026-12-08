# `query.py`

The `/query` command: make, edit or clear `QUERIES.md`.

- `/query [<text>]` makes 10 queries from `IDEA.md` and the optional text. When there is no `IDEA.md`, the text is required.
- After `/query clear`, no new query is the same as an old query.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `INPUT_KEY` | str | Key of the saved user text in the store | `"query.text"` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `queries_path` | public | Path | Return the path of `QUERIES.md` |
| `load_queries` | public | dict \| None | Read `QUERIES.md`, or return None |
| `input_hash` | public | str | Return the hash of the inputs of `QUERIES.md` |
| `run` | public | None | Run the `/query` command |

### `queries_path`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return the path of `QUERIES.md` in the project folder.

### `load_queries`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return the data from `read_document` with `queries_path` and the kind `queries`.

### `input_hash`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return `hash_text` of the text of `IDEA.md` and the saved user text.

### `run`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Command arguments | - |

#### Instructions

1. Get the project, the mode and the text. Read the idea with `paperworld.commands.idea.load_idea`.
2. If the mode is `create`:
   1. @GUARD(there is an idea or a text, `UsageError`: write `/idea` first, or give a text).
   2. Save the text under `INPUT_KEY` with `Store.set_input`.
3. Make the inputs from the text of `IDEA.md` and the saved user text.
4. Set the criterion ids to the ids of the idea, or to an empty list when there is no idea.
5. If the mode is `clear`, set the avoid list to the texts and the arXiv queries of the current `QUERIES.md`.
6. Set the merge function: when there is an idea, use the idea title as the title.
7. @PRODUCE_DOCUMENT(queries, mode, `queries_path`, inputs, `paperworld.formats.queries.check` with the criterion ids and the avoid list, merge function), with `input_hash`.
8. Show the id and the text of each query.
