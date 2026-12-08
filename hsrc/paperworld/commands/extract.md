# `extract.py`

The `/extract` command: make, edit, clear and show `SUMMARY.md` of papers.

- `/extract <ids | all>` makes the summaries that do not exist. It skips the papers with no PDF file.
- `/extract <id> edit <request>` and `/extract <id> clear` work on one paper.
- `/extract <ids | all> show` shows the summaries as cards.
- The summary does not use the idea.
- Each write updates the metadata of `SUMMARY.md`. `/extract <id> clear` keeps the time of creation and adds to the tokens.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `TASK` | str | Task of the model requests, for the model setting | `"extract"` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `summary_path` | public | Path | Return the path of the `SUMMARY.md` of a paper |
| `load_summary` | public | dict \| None | Read the `SUMMARY.md` of a paper, or return None |
| `input_hash` | public | str \| None | Return the hash of the PDF file of a paper, or None |
| `extract_one` | public | None | Make, edit or clear the summary of one paper |
| `summary_card` | public | str | Write summary data as a card for the terminal |
| `run` | public | None | Run the `/extract` command |
| `show_summaries` | public | None | Show the summaries of papers as cards |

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
4. Get the old data with `load_summary`, and the first call with `Store.last_llm_call`.
5. Get the data from `produce` with `summary`, `mode`, `summary_path`, the inputs, `paperworld.formats.summary.check`, `paperworld.formats.summary.merge` with `paper`, and `instruction`.
6. Set the `metadata` of the data from `make_metadata` with `TASK`, the metadata of the old data or None, the first call and `paperworld.formats.summary.FORMAT_VERSION`.
7. Write the data to `summary_path` with `write_document`, with `input_hash`.
8. If the paper has no title, set the title of the summary with `Store.update_paper`.

### `summary_card`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Summary data, with `metadata` | - |
| `width` | int | Width of the card, in characters | - |
| `color` | bool | True to add terminal colors | - |

#### Instructions

1. Make the header:
   1. The title.
   2. The authors joined with `, `, and the year. Use `Unknown authors` and `unknown year` when they are empty.
   3. `<paper id> · Format v<version> · <models> · <tokens> tokens`, with a comma between each group of three digits of the tokens.
   4. `Created <created> · Updated <updated>`.
2. Make the sections, in this order:
   1. `TL;DR`, `Problem` and `Method`: the paragraph, with no marker.
   2. `Key results`: each `<claim>: <value>`, with the marker `• `.
   3. `Limitations`: each item with the marker `• `.
   4. `Reusable techniques`: for each technique, `<name>: <how>` with the marker `• `, then `When to use: <when>` with two spaces as the marker.
   5. An empty list gives the text `None.`.
3. Make the footer: `Source: <source>`. When the source is empty, make no footer.
4. Return the card from `paperworld.textui.format_card` with the header, the sections, the footer, `width` and `color`.

### `run`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Paper selection, then the mode words | - |

#### Instructions

1. @GUARD(there is a paper selection, `UsageError`).
2. Get the papers with `paperworld.commands.library.select_papers`.
3. If the second argument is `show`, run `show_summaries` with the papers and the other arguments, and stop.
4. Get the mode with `parse_mode` from the other arguments.
5. If the mode is `create`, @GUARD(there are no other words, `UsageError`).
6. If the mode is not `create`, @GUARD(one paper is selected, `UsageError`).
7. For each paper:
   1. If the mode is `create` and the summary exists, show that the paper is skipped.
   2. Otherwise, run `extract_one`. If a `PaperWorldError` occurs and more than one paper is selected, show the error and continue.

### `show_summaries`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `papers` | list[dict] | Selected papers | - |
| `args` | list[str] | Words after `show` | - |

#### Instructions

1. @GUARD(`args` is empty, `UsageError`: `show` takes no other words).
2. For each paper:
   1. Read the summary with `load_summary`.
   2. If there is no summary and only one paper is selected, raise `UsageError`: the paper has no summary yet; make it with `/extract <id>`.
   3. If there is no summary, tell the user that the paper has no summary, and go to the next paper.
   4. Show the card from `summary_card`, with `paperworld.textui.card_width` and `paperworld.banner.use_color`.
