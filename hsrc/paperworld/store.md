# `store.py`

Keep settings, papers, candidates and file records in a SQLite file.

- The global store and each project store use the same tables.
- A paper is a dict with the keys `id`, `kind`, `ref`, `title`, `authors`, `year`, `abstract`, `source_url`, `pdf_url`, `status` and `added_at`.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `SCHEMA` | str | SQL that makes the tables `settings`, `inputs`, `papers`, `candidates`, `artifacts` and `llm_calls` when they do not exist | - |
| `PAPER_FIELDS` | tuple[str, ...] | Columns of the `papers` table | - |
| `CANDIDATE_FIELDS` | tuple[str, ...] | Columns of the `candidates` table, without `position` | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `_now` | private | str | Return the current UTC time as ISO text |
| `_decode` | private | dict[str, Any] \| None | Change a row into a dict, with `authors` as a list |

### `_now`

#### Arguments

None.

#### Instructions

1. Return the current UTC time as ISO text, with microseconds.

### `_decode`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `row` | sqlite3.Row \| None | Row from a query | - |

#### Instructions

1. If `row` is None, return None.
2. Change `row` into a dict. If the dict has `authors`, parse the value as JSON.
3. Return the dict.

## class `Store`

Read and write the tables of one SQLite file.

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `path` | Path | Path of the SQLite file | - |
| `conn` | sqlite3.Connection | Open connection to the file | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `__init__` | public | None | Open the file and make the tables |
| `close` | public | None | Close the connection |
| `get_setting` | public | str \| None | Return the value of a setting, or None |
| `set_setting` | public | None | Write the value of a setting |
| `delete_setting` | public | None | Remove a setting |
| `get_input` | public | str \| None | Return a saved user input, or None |
| `set_input` | public | None | Save a user input, for a later `clear` |
| `add_paper` | public | None | Add a paper |
| `update_paper` | public | None | Change fields of a paper |
| `get_paper` | public | dict \| None | Return a paper, or None |
| `list_papers` | public | list[dict] | Return all papers in the order that they were added |
| `replace_candidates` | public | None | Replace the search candidates with new ones |
| `list_candidates` | public | list[dict] | Return the search candidates in table order |
| `record_artifact` | public | None | Record the input hash of a written file |
| `get_artifact` | public | dict \| None | Return the record of a written file, or None |
| `log_llm_call` | public | None | Record one model request and its token counts |
| `last_llm_call` | public | int | Return the id of the last model request, or 0 |
| `llm_tokens_since` | public | int | Return the tokens of the model requests after a request id |

### `__init__`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `path` | Path | Path of the SQLite file | - |

#### Instructions

1. Make the parent folders of `path` when they do not exist.
2. Open a connection to `path`, with rows that act as dicts.
3. Run `SCHEMA`.

### `close`

#### Arguments

None.

#### Instructions

1. Close `self.conn`.

### `get_setting`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Setting key | - |

#### Instructions

1. Return the value from @DB_READ(`SELECT value FROM settings WHERE key = ?`, [`key`]), or None when there is no row.

### `set_setting`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Setting key | - |
| `value` | str | Setting value | - |

#### Instructions

1. @DB_WRITE:
   1. Insert `key` and `value` in `settings`, or replace the old value.

### `delete_setting`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Setting key | - |

#### Instructions

1. @DB_WRITE:
   1. Delete the row of `key` from `settings`.

### `get_input`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Input key, for example `idea.text` | - |

#### Instructions

1. Return the value from @DB_READ(`SELECT value FROM inputs WHERE key = ?`, [`key`]), or None when there is no row.

### `set_input`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `key` | str | Input key | - |
| `value` | str | User input | - |

#### Instructions

1. @DB_WRITE:
   1. Insert `key` and `value` in `inputs`, or replace the old value.

### `add_paper`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `paper` | dict | Paper with the keys in `PAPER_FIELDS` | - |

#### Instructions

1. Change the `authors` list to JSON text.
2. Set `added_at` to the current UTC time when the paper has no value.
3. @DB_WRITE:
   1. Insert the paper in `papers`.

### `update_paper`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `paper_id` | str | Id of the paper | - |
| `fields` | Any | New values by column name, as keyword arguments | - |

#### Instructions

1. @GUARD(each name in `fields` is in `PAPER_FIELDS`, `ValueError`).
2. Change the `authors` list to JSON text when `fields` has it.
3. @DB_WRITE:
   1. Update the columns of the paper `paper_id`.

### `get_paper`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `paper_id` | str | Id of the paper | - |

#### Instructions

1. Get the row from @DB_READ(`SELECT * FROM papers WHERE id = ?`, [`paper_id`]).
2. Return None when there is no row.
3. Return the row as a dict, with `authors` as a list.

### `list_papers`

#### Arguments

None.

#### Instructions

1. Get the rows from @DB_READ(`SELECT * FROM papers ORDER BY added_at, rowid`).
2. Return each row as a dict, with `authors` as a list.

### `replace_candidates`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `candidates` | list[dict] | New candidates in table order | - |

#### Instructions

1. @DB_WRITE:
   1. Delete all rows of `candidates`.
   2. Insert each candidate with its position in the list, from 1.

### `list_candidates`

#### Arguments

None.

#### Instructions

1. Get the rows from @DB_READ(`SELECT * FROM candidates ORDER BY position`).
2. Return each row as a dict, with `authors` as a list.

### `record_artifact`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `path` | str | Path of the file, relative to the project folder | - |
| `kind` | str | Document kind | - |
| `input_hash` | str | Hash of the inputs that made the file | - |

#### Instructions

1. @DB_WRITE:
   1. Insert `path`, `kind`, `input_hash` and the current UTC time in `artifacts`, or replace the old row.

### `get_artifact`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `path` | str | Path of the file, relative to the project folder | - |

#### Instructions

1. Return the row from @DB_READ(`SELECT * FROM artifacts WHERE path = ?`, [`path`]) as a dict, or None.

### `log_llm_call`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `task` | str | Task of the request | - |
| `model` | str | Model of the request | - |
| `prompt_tokens` | int | Tokens sent | - |
| `completion_tokens` | int | Tokens received | - |

#### Instructions

1. @DB_WRITE:
   1. Insert the values and the current UTC time in `llm_calls`.

### `last_llm_call`

#### Arguments

None.

#### Instructions

1. Return the largest `id` from @DB_READ(`SELECT MAX(id) FROM llm_calls`, []). If the table is empty, return 0.

### `llm_tokens_since`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `call_id` | int | Id of a request from `Store.last_llm_call` | - |

#### Instructions

1. Return the sum of `prompt_tokens` and `completion_tokens` from @DB_READ(`SELECT ... FROM llm_calls WHERE id > ?`, [`call_id`]). If there are no rows, return 0.
