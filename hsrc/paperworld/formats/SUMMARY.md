# formats

## Description

Define, write, read and check the five strict Markdown documents.

- The documents are `IDEA.md`, `QUERIES.md`, `SUMMARY.md`, `EVALUATION.md` and `ACTIONS.md`.
- The model gives JSON data. The code checks the data and writes the Markdown text from a fixed template.
- The code reads a document back into the same data, also after a hand edit, and checks the data again.

## Architecture

| Object | Kind | Description |
| --- | --- | --- |
| `__init__.py` | file | Find the format module of each document kind. |
| `schema.py` | file | Check JSON data against a small JSON schema. |
| `markdown.py` | file | Read and write the Markdown parts that all documents use. |
| `idea.py` | file | The format of `IDEA.md`. |
| `queries.py` | file | The format of `QUERIES.md`. |
| `summary.py` | file | The format of `SUMMARY.md`. |
| `evaluation.py` | file | The format of `EVALUATION.md`. |
| `actions.py` | file | The format of `ACTIONS.md`. |

### `__init__.py`

Find the format module of each document kind.

### `schema.py`

Check JSON data against a small JSON schema.

- Support only the schema parts that the documents use: objects, arrays, strings, integers, enums and limits.

### `markdown.py`

Read and write the Markdown parts that all documents use.

- The parts are front matter, sections, bullet lists and tables.

### `idea.py`

The format of `IDEA.md`.

- Each evaluation criterion has an id: `C1`, `C2` and so on.

### `queries.py`

The format of `QUERIES.md`.

- The document has exactly 10 queries, `Q1` to `Q10`.

### `summary.py`

The format of `SUMMARY.md`.

- The summary does not use the idea. Thus one summary is correct for all ideas.

### `evaluation.py`

The format of `EVALUATION.md`.

- The front matter gives the verdict and the score, so that the code can read them.

### `actions.py`

The format of `ACTIONS.md`.

- Each action refers to idea criteria and to source papers.
