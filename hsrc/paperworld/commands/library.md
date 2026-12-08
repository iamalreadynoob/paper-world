# `library.py`

The `/search`, `/download`, `/add` and `/papers` commands.

- `/search` keeps its results as numbered candidates. `/download` uses these numbers, or `all` for all candidates.
- `/papers` shows each paper, its PDF status and the state of its documents.

## Module

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `parse_options` | public | tuple[dict[str, str], list[str]] | Split command arguments into `--name value` options and other words |
| `select_papers` | public | list[dict] | Find papers by `all`, by numbers from `/papers` or by ids |
| `search` | public | None | Run the `/search` command |
| `download` | public | None | Run the `/download` command |
| `add` | public | None | Run the `/add` command |
| `papers` | public | None | Run the `/papers` command |

### `parse_options`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `args` | list[str] | Command arguments | - |
| `names` | list[str] | Option names without `--` | - |

#### Instructions

1. For each argument:
   1. If the argument is `--` followed by a name in `names`:
      1. @GUARD(a value comes after the option, `UsageError`).
      2. Keep the next argument as the option value.
   2. If the argument starts with `--` and is not a known option, raise `UsageError`.
   3. Otherwise, add the argument to the words.
2. Return the options and the words.

### `select_papers`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `project` | Project | Open project | - |
| `spec` | str | `all`, or numbers and ids separated by commas | - |

#### Instructions

1. Get all papers with `Store.list_papers`.
2. If `spec` is `all`, return all papers.
3. For each part of `spec`:
   1. If the part is a number, @GUARD(the number is in the list, `UsageError`) and select the paper at that position, from 1.
   2. Otherwise, @GUARD(the project has a paper with the id, `UsageError`) and select the paper.
4. Return the selected papers.

### `search`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Command arguments | - |

#### Instructions

1. Read the options `max`, `category` and `since` with `parse_options`. Use the settings `search.max_results` and `search.category` for the missing options.
2. @VALIDATE(the options and the words, rules):
   1. There are words: `Qn` or a text.
   2. `max` is a whole number more than 0.
   3. `since` is a year of 4 digits, when it is given.
3. If the words are one query id such as `Q3`, get the arXiv query of that id from `paperworld.commands.query.load_queries`.
4. Otherwise, use the words as a text.
5. Make the query with `paperworld.sources.arxiv.build_query`, and show the query.
6. Get the results with `paperworld.sources.arxiv.search`.
7. Save the results with `Store.replace_candidates`.
8. Show a table with the number, the arXiv id, the year, the title, and a mark for the papers that are already in the project.

### `download`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | `all`, or candidate numbers separated by commas or spaces | - |

#### Instructions

1. Get the candidates with `Store.list_candidates`. @GUARD(there are candidates, `UsageError`: run `/search` first).
2. @GUARD(`args` has words, `UsageError`).
3. If the words are only `all`, use the numbers of all candidates.
4. For each number:
   1. @GUARD(the number is a candidate number, `UsageError`).
   2. If the paper is already in the project, show that and go to the next number.
   3. Add the paper with `paperworld.sources.resolve.add_arxiv` and the candidate metadata.
   4. If a `PaperWorldError` occurs, show the error and go to the next number.
   5. Show the paper id and its status.

### `add`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Reference and the options `--kind` and `--to` | - |

#### Instructions

1. Read the options `kind` and `to` with `parse_options`. @GUARD(there is one reference, `UsageError`).
2. If `to` is given, attach the PDF file with `paperworld.sources.resolve.attach_pdf`.
3. Otherwise, add the paper with `paperworld.sources.resolve.add_reference`.
4. Show the paper id and its status. If the status is `needs-pdf`, show how to attach a PDF file.

### `papers`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `ctx` | Context | Command context | - |
| `args` | list[str] | Not used | - |

#### Instructions

1. Get all papers with `Store.list_papers`. If there are none, tell the user to use `/search` or `/add`.
2. For each paper:
   1. Get the summary state with `artifact_state` and `paperworld.commands.extract.input_hash`.
   2. Get the evaluation state with `artifact_state` and `paperworld.commands.evaluate.input_hash`. When the state is `ok`, show the verdict.
3. Show a table with the number, the id, the status, the summary state, the evaluation state and the title.
