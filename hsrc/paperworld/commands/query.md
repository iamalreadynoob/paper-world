# `query.py`

The `/query` command: make, edit, clear, show and add to `QUERIES.md`.

- `/query create [<text>]` makes 10 queries from `IDEA.md` and the optional text. When there is no `IDEA.md`, the text is required.
- When `QUERIES.md` exists, `/query create [<text>]` adds 10 new queries after the old queries. The old queries stay. No new query is the same as an old query.
- `/query show` shows all queries as a card.
- `/query` with no subcommand, or with an unknown one, is an error.
- Each query has the date when it was added. `/query edit` keeps the dates of the queries.
- `/query clear` replaces all queries with 10 new queries. No new query is the same as an old query.
- Each write updates the metadata of `QUERIES.md`. `/query clear` keeps the time of creation and adds to the tokens.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `INPUT_KEY` | str | Key of the saved user text in the store | `"query.text"` |
| `TASK` | str | Task of the model requests, for the model setting | `"query"` |
| `SUBCOMMANDS` | tuple[str, ...] | Subcommands of `/query` | `("create", "edit", "clear", "show")` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `queries_path` | public | Path | Return the path of `QUERIES.md` |
| `load_queries` | public | dict \| None | Read `QUERIES.md`, or return None |
| `input_hash` | public | str | Return the hash of the inputs of `QUERIES.md` |
| `queries_card` | public | str | Write query data as a card for the terminal |
| `run` | public | None | Run the `/query` command |
| `show_queries` | public | None | Show `QUERIES.md` as a card |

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

### `queries_card`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Query data, with `dates` and `metadata` | - |
| `width` | int | Width of the card, in characters | - |
| `color` | bool | True to add terminal colors | - |

#### Instructions

1. Make the header:
   1. `paperworld.formats.queries.TITLE`.
   2. `Format v<version> · <models> · <tokens> tokens`, with a comma between each group of three digits of the tokens.
   3. `Created <created> · Updated <updated>`.
2. Make the section `Queries Table`: for each query, the text with the query id as the marker. Then, with spaces as the marker, `arXiv: <arXiv query>` and `Criteria <criteria> · Added <date>`. Use `-` when the query has no criteria. Put an empty line between two queries.
3. Make the footer: `<n> queries. Run one with /search Q1.`, with `query` when there is 1 query.
4. Return the card from `paperworld.textui.format_card` with the header, the section, the footer, `width` and `color`.

### `run`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Command arguments: a subcommand of `SUBCOMMANDS` and its words | - |

#### Instructions

1. Get the project. @GUARD(the first argument is in `SUBCOMMANDS`, `UsageError`: give the subcommands).
2. If the first argument is `show`, run `show_queries` with the other arguments, and stop.
3. If the first argument is `create`, set the mode to `create` and the text to the other arguments. Else get the mode and the text with `parse_mode`.
4. Read the idea with `paperworld.commands.idea.load_idea`, and the old data with `load_queries`.
5. If the mode is `create`:
   1. @GUARD(there is an idea or a text, `UsageError`: write `/idea` first, or give a text).
   2. If there is old data, change the mode to `append`.
6. If the mode is `create`, save the text under `INPUT_KEY` with `Store.set_input`. If the mode is `append` and the text is not empty, do the same.
7. Make the inputs from the text of `IDEA.md` and the saved user text.
8. Set the criterion ids to the ids of the idea, or to an empty list when there is no idea.
9. Set the check: `paperworld.formats.queries.check` with the criterion ids and:
   1. For `create`: the count `COUNT`.
   2. For `clear`: the count `COUNT`, and the texts and the arXiv queries of the old data as the avoid list.
   3. For `append`: the count of the old queries plus `COUNT`.
   4. For `edit`: no count.
10. For `append`, set the request: write `COUNT` new queries, with the ids that come after the last old id.
11. Set the merge function:
    1. For `append`, put the old queries before the queries of the model.
    2. Give each query its date in the old data, for `edit` and `append`. Give the other queries the current UTC date, in `DATE_FORMAT`.
12. Get the first call with `Store.last_llm_call`.
13. Get the data from `produce` with `queries`, the mode, `queries_path`, the inputs, the check, the merge function, and the change request for `edit` or the request for `append`.
14. Set the `metadata` of the data from `make_metadata` with `TASK`, the metadata of the old data or None, the first call and `paperworld.formats.queries.FORMAT_VERSION`.
15. Write the data to `queries_path` with `write_document`, with `input_hash`.
16. Show the id and the text of each query. For `append`, show only the new queries, and tell the ids that were added.

### `show_queries`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Other arguments of `/query show` | - |

#### Instructions

1. @GUARD(`args` is empty, `UsageError`: `show` takes no other words).
2. Get the data with `load_queries`. @GUARD(the data is not None, `UsageError`: `QUERIES.md` does not exist yet; make it with `/query create`).
3. Show the card from `queries_card`, with `paperworld.textui.card_width` and `paperworld.banner.use_color`.
