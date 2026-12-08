# `documents.py`

The shared engine that makes, edits and clears the strict documents.

- `create` makes a document that does not exist.
- `edit` sends the current document and the change request. The model changes only the asked parts.
- `clear` makes the document again from the same inputs. The model gets the old document once, as content that it must not repeat. Then the new document replaces the old document.
- `append` sends the current document and a request for new items. The model gives only the new items, which must not repeat the current items. The command adds them to the document.
- `make_metadata` gives the metadata of a document: the models, the total tokens, and the times of creation and of the last update.
- The engine records a hash of the inputs of each document. `/papers` uses the hash to show stale documents.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `TASKS` | dict[str, str] | Model task of each document kind | `idea`: `idea`, `queries`: `query`, `summary`: `extract`, `evaluation`: `evaluate`, `actions`: `actionable` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `parse_mode` | public | tuple[str, str] | Read the mode and the text from command arguments |
| `hash_text` | public | str | Return a short hash of texts |
| `read_text` | public | str | Return the text of a file, or an empty text |
| `read_document` | public | dict \| None | Read and check a document file, or return None |
| `produce` | public | dict | Get the data of a document from the model, for one mode |
| `write_document` | public | None | Write a document file and record its input hash |
| `make_metadata` | public | dict | Return the metadata of a document after a write |
| `artifact_state` | public | str | Tell if a document is missing, current or stale |

### `parse_mode`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `args` | list[str] | Command arguments | - |

#### Instructions

1. If the first argument is `edit`:
   1. @GUARD(there is text after `edit`, `UsageError`: give the change request).
   2. Return `edit` and the text after `edit`.
2. If the first argument is `clear`:
   1. @GUARD(there is no text after `clear`, `UsageError`).
   2. Return `clear` and an empty text.
3. Return `create` and all arguments joined with spaces.

### `hash_text`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `parts` | str | Texts, as positional arguments | - |

#### Instructions

1. Return the first 16 characters of the SHA-256 hash of the parts, with a zero character between the parts.

### `read_text`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `path` | Path | File path | - |

#### Instructions

1. If `path` is a file, return its text. Otherwise return an empty text.

### `read_document`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `path` | Path | Document file | - |
| `kind` | str | Document kind | - |

#### Instructions

1. If `path` is not a file, return None.
2. Return the data from the `parse` function of `paperworld.formats.get_format` with `kind`.

### `produce`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `kind` | str | Document kind | - |
| `mode` | str | `create`, `edit`, `clear` or `append` | - |
| `path` | Path | Document file | - |
| `inputs` | str | Input text for the model | - |
| `check` | Callable[[dict], list[str]] | Function that returns the errors of the full data | - |
| `merge` | Callable[[dict], dict] \| None | Function that adds the known data to the model answer | `None` |
| `instruction` | str \| None | Change request, for `edit`, or the request for new items, for `append` | `None` |

#### Instructions

1. If `mode` is `create`, @GUARD(`path` does not exist, `UsageError`: use `edit` or `clear`).
2. If `mode` is `edit`, `clear` or `append`:
   1. Read the current data with `read_document`. @GUARD(the data is not None, `UsageError`: make the document first).
   2. Keep only the keys of the `SCHEMA` of the format, and write them as JSON text.
3. Get the messages from `paperworld.prompts.build_messages` with `kind`, `mode`, `inputs`, the JSON text and `instruction`.
4. Make a full check: apply `flatten_text`, then `merge` when it is not None, then `check`.
5. Get the data from `paperworld.llm.generate` with the task of `kind` in `TASKS`, the format `SCHEMA` and the full check.
6. Return the data after `flatten_text` and `merge`.

### `write_document`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `kind` | str | Document kind | - |
| `path` | Path | Document file | - |
| `data` | dict | Full document data | - |
| `input_hash` | str | Hash of the inputs | - |

#### Instructions

1. Write the text from the `render` function of the format with @SAVE_FILE(text, `path`, text).
2. Record `path`, `kind` and `input_hash` with `Store.record_artifact`.

### `make_metadata`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `task` | str | Model task of the document | - |
| `previous` | dict \| None | Metadata of the old document, or None for a new document | - |
| `first_call` | int | Id from `Store.last_llm_call` before the model requests | - |
| `version` | int | Format version of the document | - |

#### Instructions

1. Get the project with `Context.require_project`.
2. Start from `previous`. If `previous` is None, start with no models, 0 tokens and no time of creation.
3. Add the model of `task` from `Settings.model_for` to the models, if the models do not have it.
4. Add the tokens from `Store.llm_tokens_since` with `first_call`.
5. Write the current UTC time with `paperworld.formats.metadata.TIME_FORMAT`. Set `updated` to this time. If there is no time of creation, set `created` to this time.
6. Return the metadata, with `version` as the format version.

### `artifact_state`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `path` | Path | Document file | - |
| `input_hash` | str \| None | Hash of the current inputs, or None when an input is missing | - |

#### Instructions

1. If `path` is not a file, return `-`.
2. If the store has a record of `path` and its hash is not equal to `input_hash`, return `stale`.
3. Return `ok`.
