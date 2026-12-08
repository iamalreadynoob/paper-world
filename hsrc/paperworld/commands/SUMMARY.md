# commands

## Description

The slash commands of the shell.

- Each command function gets a `Context` and the list of command arguments.
- The document commands share one engine for the modes `create`, `edit` and `clear`.

## Architecture

| Object | Kind | Description |
| --- | --- | --- |
| `__init__.py` | file | Give the command tables of the selection level and of the project level. |
| `documents.py` | file | The shared engine that makes, edits and clears the strict documents. |
| `idea.py` | file | The `/idea` command: make, edit or clear `IDEA.md`. |
| `query.py` | file | The `/query` command: make, edit or clear `QUERIES.md`. |
| `library.py` | file | The `/search`, `/download`, `/add` and `/papers` commands. |
| `extract.py` | file | The `/extract` command: make, edit or clear `SUMMARY.md` of papers. |
| `evaluate.py` | file | The `/evaluate` command: make, edit or clear `EVALUATION.md` of papers. |
| `actionable.py` | file | The `/actionable` command: make, edit or clear `ACTIONS.md`. |
| `skill.py` | file | The `/skill` command: make a Claude Code skill from the project files. |
| `settings.py` | file | The `/set`, `/unset` and `/config` commands. |
| `folder.py` | file | The `/open` command: open the project folder in the file manager of the system. |

### `__init__.py`

Give the command tables of the selection level and of the project level.

- The shell itself runs `/list`, `/exit`, `/clear` and `/help`.

### `documents.py`

The shared engine that makes, edits and clears the strict documents.

- `create` makes a document that does not exist.
- `edit` changes a document as the user tells, and keeps all other parts.
- `clear` makes the document again from the same inputs. The model gets the old document as content that it must not repeat. The old document is not kept.

### `idea.py`

The `/idea` command: make, edit or clear `IDEA.md`.

### `query.py`

The `/query` command: make, edit or clear `QUERIES.md`.

- A new set of queries after `clear` has no query from the old set.

### `library.py`

The `/search`, `/download`, `/add` and `/papers` commands.

### `extract.py`

The `/extract` command: make, edit or clear `SUMMARY.md` of papers.

### `evaluate.py`

The `/evaluate` command: make, edit or clear `EVALUATION.md` of papers.

### `actionable.py`

The `/actionable` command: make, edit or clear `ACTIONS.md`.

- Use only the papers with the verdict `adopt` or `maybe`.

### `skill.py`

The `/skill` command: make a Claude Code skill from the project files.

### `settings.py`

The `/set`, `/unset` and `/config` commands.

### `folder.py`

The `/open` command: open the project folder in the file manager of the system.
