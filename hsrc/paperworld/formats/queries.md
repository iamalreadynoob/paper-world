# `queries.py`

The format of `QUERIES.md`.

- The data keys are `title` and `queries`. A query has an `id`, a `text`, an `arxiv_query` and a list of `criteria`.
- The document has exactly 10 queries, `Q1` to `Q10`.

```markdown
# Queries: <title>

| # | Query | arXiv query | Criteria |
| --- | --- | --- | --- |
| Q1 | <plain text> | `<arXiv query>` | C1, C3 |
```

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `FILE_NAME` | str | File name of the document | `"QUERIES.md"` |
| `COUNT` | int | Number of queries | `10` |
| `HEADERS` | list[str] | Column names of the table | `["#", "Query", "arXiv query", "Criteria"]` |
| `SCHEMA` | dict | JSON schema of the data | - |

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
| `data` | dict | Query data | - |
| `criteria_ids` | list[str] \| None | Criterion ids of `IDEA.md`, or None to skip the check | `None` |
| `avoid` | list[str] \| None | Query texts and arXiv queries of the earlier version, for `clear` | `None` |

#### Instructions

1. Get the errors from `check_schema` with `SCHEMA`. If there are errors, return them.
2. Add an error when the ids are not `Q1` to `Q10`, in order.
3. Add an error for each query text that is the same as an earlier text, with no difference in case.
4. Add an error for each arXiv query that has a backtick.
5. If `criteria_ids` is not None, add an error for each criterion that is not in `criteria_ids`.
6. If `avoid` is not None, add an error for each query text or arXiv query that is in `avoid`, with no difference in case.
7. Return the errors.

### `render`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Query data | - |

#### Instructions

1. Write the title line.
2. Write the table with `render_table`: the id, the text, the arXiv query in backticks, and the criteria joined with `, `, or `-` when there are none.
3. Return the text.

### `parse`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | `QUERIES.md` text | - |

#### Instructions

1. @STRICT_PARSE(`text`, `FILE_NAME`):
   1. Read the title with `parse_title` and the prefix `Queries: `.
   2. If a header follows the title line, raise `ValueError`. Read the table with `parse_table` and `HEADERS`.
   3. For each row, remove the backticks around the arXiv query, and read the criteria with `split_list`.
