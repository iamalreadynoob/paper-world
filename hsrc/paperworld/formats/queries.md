# `queries.py`

The format of `QUERIES.md`.

- The data keys are `queries`, `dates` and `metadata`. A query has an `id`, a `text`, an `arxiv_query` and a list of `criteria`.
- The model gives only `queries`. The code writes `dates`, the date when each query id was added, and `metadata` with `paperworld.formats.metadata`.
- The title is always `Queries`.
- The ids are `Q1`, `Q2` and so on, in order. A new set has `COUNT` queries. New sets come after the old queries, so the document can have more than `COUNT` queries.
- No query text and no arXiv query repeats an earlier one in the document.
- The parser reads only the format version `FORMAT_VERSION`.

```markdown
# Queries

## Metadata

- **Format version**: 1
- **Models**: <model>, <model>
- **Tokens**: 12,345
- **Created**: 2026-12-08 14:02 UTC
- **Updated**: 2026-12-08 15:40 UTC

## Queries Table

| # | Query | arXiv query | Criteria | Date |
| --- | --- | --- | --- | --- |
| Q1 | <plain text> | `<arXiv query>` | C1, C3 | 2026-12-08 |
```

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `FILE_NAME` | str | File name of the document | `"QUERIES.md"` |
| `FORMAT_VERSION` | int | Version of the format that this module writes and reads | `1` |
| `TITLE` | str | Title of the document | `"Queries"` |
| `COUNT` | int | Number of queries in one new set | `10` |
| `SECTIONS` | list[str] | `##` sections, in order | `["Metadata", "Queries Table"]` |
| `HEADERS` | list[str] | Column names of the table | `["#", "Query", "arXiv query", "Criteria", "Date"]` |
| `DATE_FORMAT` | str | `strftime` format of the dates | `"%Y-%m-%d"` |
| `SCHEMA` | dict | JSON schema of the data from the model, without `dates` and `metadata`; 1 or more queries | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `check` | public | list[str] | Return the errors of query data |
| `render` | public | str | Write query data as `QUERIES.md` text |
| `parse` | public | dict | Read `QUERIES.md` text into query data |

### `check`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Query data, with or without `dates` and `metadata` | - |
| `criteria_ids` | list[str] \| None | Criterion ids of `IDEA.md`, or None to skip the check | `None` |
| `avoid` | list[str] \| None | Query texts and arXiv queries of the earlier version, for `clear` | `None` |
| `count` | int \| None | Number of queries that the data must have, or None to skip the check | `None` |

#### Instructions

1. Get the errors from `check_schema` with `SCHEMA`, for the data without `dates` and `metadata`. If there are errors, return them.
2. If `count` is not None, add an error when the number of queries is not `count`.
3. Add an error when the ids are not `Q1`, `Q2` and so on, in order.
4. Add an error for each query text or arXiv query that is the same as an earlier one in the data, with no difference in case.
5. Add an error for each arXiv query that has a backtick.
6. If `criteria_ids` is not None, add an error for each criterion that is not in `criteria_ids`.
7. If `avoid` is not None, add an error for each query text or arXiv query that is in `avoid`, with no difference in case.
8. If the data has `dates`, add an error for each query with no date in `DATE_FORMAT`.
9. Return the errors.

### `render`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Query data, with `dates` and `metadata` | - |

#### Instructions

1. Write the title line with `TITLE`.
2. Write the `Metadata` section with `paperworld.formats.metadata.render`.
3. Write the `Queries Table` section: the table from `render_table`, with the id, the text, the arXiv query in backticks, the criteria joined with `, ` or `-` when there are none, and the date.
4. Return the text.

### `parse`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | `QUERIES.md` text | - |

#### Instructions

1. @STRICT_PARSE(`text`, `FILE_NAME`):
   1. Read the title with `parse_title` and no prefix. @GUARD(the title is `TITLE`, `ValueError`).
   2. Read the `##` sections with `split_sections` and `expect_sections` with `SECTIONS`. Check that no text comes before them with `no_preamble`.
   3. Read `Metadata` with `paperworld.formats.metadata.parse` and `FORMAT_VERSION`.
   4. Read the table of `Queries Table` with `parse_table` and `HEADERS`.
   5. For each row, remove the backticks around the arXiv query, read the criteria with `split_list`, and keep the date under the query id in `dates`.
