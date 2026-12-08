# `extract.py`

The `/extract` command: make, edit or clear `SUMMARY.md` of papers.

- `/extract <ids | all>` makes the summaries that do not exist. It skips the papers with no PDF file.
- `/extract <id> edit <request>` and `/extract <id> clear` work on one paper.
- The summary does not use the idea.

## Module

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `summary_path` | public | Path | Return the path of the `SUMMARY.md` of a paper |
| `load_summary` | public | dict \| None | Read the `SUMMARY.md` of a paper, or return None |
| `input_hash` | public | str \| None | Return the hash of the PDF file of a paper, or None |
| `extract_one` | public | None | Make, edit or clear the summary of one paper |
| `run` | public | None | Run the `/extract` command |

### `summary_path`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `paper_id` | str | Id of the paper | - |

#### Instructions

1. Return the path of `SUMMARY.md` in the paper folder.

### `load_summary`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `paper_id` | str | Id of the paper | - |

#### Instructions

1. Return the data from `read_document` with `summary_path` and the kind `summary`.

### `input_hash`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `paper_id` | str | Id of the paper | - |

#### Instructions

1. If the paper folder has no PDF file, return None.
2. Return `hash_text` of the SHA-256 hash of the PDF file.

### `extract_one`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `paper` | dict | Paper from the store | - |
| `mode` | str | `create`, `edit` or `clear` | - |
| `instruction` | str \| None | Change request, for `edit` | - |

#### Instructions

1. @GUARD(the paper has the status `ready`, `UsageError`: attach a PDF file with `/add <pdf> --to <id>`).
2. Get the text of the PDF file with `paperworld.pdftext.pdf_to_text` and the setting `extract.max_chars`.
3. Make the inputs from the known metadata and the text.
4. @PRODUCE_DOCUMENT(summary, `mode`, `summary_path`, inputs, `paperworld.formats.summary.check`, `paperworld.formats.summary.merge` with `paper`), with `input_hash`.
5. If the paper has no title, set the title of the summary with `Store.update_paper`.

### `run`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Paper selection, then the mode words | - |

#### Instructions

1. @GUARD(there is a paper selection, `UsageError`).
2. Get the papers with `paperworld.commands.library.select_papers`, and the mode with `parse_mode` from the other arguments.
3. If the mode is `create`, @GUARD(there are no other words, `UsageError`).
4. If the mode is not `create`, @GUARD(one paper is selected, `UsageError`).
5. For each paper:
   1. If the mode is `create` and the summary exists, show that the paper is skipped.
   2. Otherwise, run `extract_one`. If a `PaperWorldError` occurs and more than one paper is selected, show the error and continue.
