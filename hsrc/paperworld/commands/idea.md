# `idea.py`

The `/idea` command: make, edit or clear `IDEA.md`.

- `/idea <text>` makes `IDEA.md` from the project description of the user.
- `/idea edit <request>` and `/idea clear` use the shared engine.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `INPUT_KEY` | str | Key of the saved project description in the store | `"idea.text"` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `idea_path` | public | Path | Return the path of `IDEA.md` |
| `load_idea` | public | dict \| None | Read `IDEA.md`, or return None |
| `run` | public | None | Run the `/idea` command |

### `idea_path`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return the path of `IDEA.md` in the project folder.

### `load_idea`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |

#### Instructions

1. Return the data from `read_document` with `idea_path` and the kind `idea`.

### `run`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Command arguments | - |

#### Instructions

1. Get the project with `Context.require_project`, and the mode and the text with `parse_mode`.
2. If the mode is `create`:
   1. @GUARD(the text is not empty, `UsageError`: describe the project idea).
   2. Save the text under `INPUT_KEY` with `Store.set_input`.
3. Set the description to the saved text. If there is no saved text, use the text of `IDEA.md`.
4. Make the inputs from the description.
5. @PRODUCE_DOCUMENT(idea, mode, `idea_path`, inputs, `paperworld.formats.idea.check`, None), with the hash of the description.
