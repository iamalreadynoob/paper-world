# `textui.py`

Format text tables for the shell output.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `MAX_CELL` | int | Largest number of characters in one table cell | `60` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `shorten` | public | str | Cut a text to a width, with an ellipsis at the end |
| `format_table` | public | str | Format rows as a text table with aligned columns |

### `shorten`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | Text to cut | - |
| `width` | int | Largest number of characters | - |

#### Instructions

1. Replace each group of whitespace in `text` with one space.
2. If the text has `width` characters or fewer, return the text.
3. Return the first `width` - 1 characters, then `…`.

### `format_table`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `headers` | list[str] | Column names | - |
| `rows` | list[list[str]] | Cell texts, one list for each row | - |

#### Instructions

1. Cut each cell with `shorten` to `MAX_CELL` characters.
2. Set the width of each column to the longest text in the column, the header included.
3. Write the header line, a line of dashes, then one line for each row.
4. Put two spaces between the columns.
5. Return the lines as one text.
