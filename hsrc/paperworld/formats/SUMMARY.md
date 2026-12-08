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
| `metadata.py` | file | The `Metadata` section that the documents put after their title. |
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

### `metadata.py`

The `Metadata` section that the documents put after their title.

- The section has the format version, the models, the total tokens, and the times of creation and of the last update.
- The code writes the section, not the model.

### `idea.py`

The format of `IDEA.md`.

- Each evaluation criterion has an id: `C1`, `C2` and so on.
- The `Metadata` section comes after the title.

### `queries.py`

The format of `QUERIES.md`.

- Each new set has 10 queries. New sets come after the old queries, so the ids go on: `Q11`, `Q12` and so on.
- Each query has the date when it was added. The `Metadata` section comes after the title.

### `summary.py`

The format of `SUMMARY.md`.

- The summary does not use the idea. Thus one summary is correct for all ideas.
- The paper data is in the front matter. The `Metadata` section comes after the title.

### `evaluation.py`

The format of `EVALUATION.md`.

- The front matter gives the verdict and the score, so that the code can read them.
- The paper id, the verdict and the score are in the front matter. The `Metadata` section comes after the title.

### `actions.py`

The format of `ACTIONS.md`.

- Each action refers to idea criteria and to source papers.
- The actions are in the `Action Space` section. The `Metadata` section comes after the title.
