# `query.py`

The `/query` command: make, edit, clear and add to `QUERIES.md`.

- `/query [<text>]` makes 10 queries from `IDEA.md` and the optional text. When there is no `IDEA.md`, the text is required.
- When `QUERIES.md` exists, `/query [<text>]` adds 10 new queries after the old queries. The old queries stay. No new query is the same as an old query.
- Each query has the date when it was added. `/query edit` keeps the dates of the queries.
- `/query clear` replaces all queries with 10 new queries. No new query is the same as an old query.
- Each write updates the metadata of `QUERIES.md`. `/query clear` keeps the time of creation and adds to the tokens.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `INPUT_KEY` | str | Key of the saved user text in the store | `"query.text"` |
| `TASK` | str | Task of the model requests, for the model setting | `"query"` |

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

1. Get the project, the mode and the text. Read the idea with `paperworld.commands.idea.load_idea`, and the old data with `load_queries`.
2. If the mode is `create` and there is old data, change the mode to `append`.
3. If the mode is `create`:
   1. @GUARD(there is an idea or a text, `UsageError`: write `/idea` first, or give a text).
   2. Save the text under `INPUT_KEY` with `Store.set_input`.
4. If the mode is `append` and the text is not empty, save the text under `INPUT_KEY` with `Store.set_input`.
5. Make the inputs from the text of `IDEA.md` and the saved user text.
6. Set the criterion ids to the ids of the idea, or to an empty list when there is no idea.
7. Set the check: `paperworld.formats.queries.check` with the criterion ids and:
   1. For `create`: the count `COUNT`.
   2. For `clear`: the count `COUNT`, and the texts and the arXiv queries of the old data as the avoid list.
   3. For `append`: the count of the old queries plus `COUNT`.
   4. For `edit`: no count.
8. For `append`, set the request: write `COUNT` new queries, with the ids that come after the last old id.
9. Set the merge function:
   1. For `append`, put the old queries before the queries of the model.
   2. Give each query its date in the old data, for `edit` and `append`. Give the other queries the current UTC date, in `DATE_FORMAT`.
10. Get the first call with `Store.last_llm_call`.
11. Get the data from `produce` with `queries`, the mode, `queries_path`, the inputs, the check, the merge function, and the change request for `edit` or the request for `append`.
12. Set the `metadata` of the data from `make_metadata` with `TASK`, the metadata of the old data or None, the first call and `paperworld.formats.queries.FORMAT_VERSION`.
13. Write the data to `queries_path` with `write_document`, with `input_hash`.
14. Show the id and the text of each query. For `append`, show only the new queries, and tell the ids that were added.
