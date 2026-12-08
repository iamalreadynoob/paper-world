# `markdown.py`

Read and write the Markdown parts that all documents use.

- The parts are front matter, a title line, sections, bullet lists, paragraphs and tables.
- A read function raises `ValueError` with a clear message when the text does not obey the structure.
- An empty list is written as the one bullet `- None.`.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `NONE_ITEM` | str | Bullet text of an empty list | `"None."` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `one_line` | public | str | Change each group of whitespace to one space |
| `flatten_text` | public | Any | Apply `one_line` to each string in nested data |
| `split_frontmatter` | public | tuple[dict, str] | Split a text into YAML front matter and body |
| `join_frontmatter` | public | str | Write YAML front matter before a body |
| `parse_title` | public | tuple[str, str] | Read the `#` title line and return the title and the rest |
| `split_sections` | public | tuple[str, list[tuple[str, str]]] | Split a text at the headers of one level |
| `expect_sections` | public | dict[str, str] | Check the section names and their order |
| `parse_paragraph` | public | str | Read a paragraph that is not empty |
| `parse_bullets` | public | list[str] | Read a bullet list |
| `render_bullets` | public | str | Write a bullet list |
| `parse_table` | public | list[list[str]] | Read a table with known column names |
| `render_table` | public | str | Write a table |
| `match_line` | public | tuple[str, ...] | Read the groups of one line that must match a pattern |
| `no_preamble` | public | None | Make sure that no text comes before the first header of a part |
| `split_list` | public | list[str] | Read a list of ids separated by commas |
| `_split_row` | private | list[str] | Split a table row into cells |
| `_escape` | private | str | Write `\|` in place of `|` in a cell |

### `one_line`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | Text | - |

#### Instructions

1. Return `text` with each group of whitespace changed to one space, and without spaces at the start and at the end.

### `flatten_text`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `value` | Any | String, list, dict or other value | - |

#### Instructions

1. If `value` is a string, return `one_line(value)`.
2. If `value` is a list or a dict, return a copy with `flatten_text` applied to each item.
3. Return `value`.

### `split_frontmatter`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | Document text | - |

#### Instructions

1. If `text` does not start with a `---` line, return an empty dict and `text`.
2. Find the next `---` line. If there is none, raise `ValueError`.
3. Parse the lines between them as YAML. If the result is not a dict, raise `ValueError`.
4. Return the dict and the text after the second `---` line.

### `join_frontmatter`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `meta` | dict | Front matter values, in order | - |
| `body` | str | Document body | - |

#### Instructions

1. Return a `---` line, `meta` as YAML in the given key order, a `---` line, an empty line and `body`.

### `parse_title`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | Document body | - |
| `prefix` | str | Text that the title must start with, for example `Idea: ` | - |

#### Instructions

1. Find the first line that is not empty.
2. If the line does not start with `# ` and `prefix`, raise `ValueError` with the expected start.
3. Return the title without `# ` and `prefix`, and the text after the line.

### `split_sections`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | Text | - |
| `level` | int | Header level, for example 2 for `##` | - |

#### Instructions

1. Find each line that starts with `level` times `#` and one space.
2. Return the text before the first header, and a list of the header names with the text under each header.

### `expect_sections`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `sections` | list[tuple[str, str]] | Sections from `split_sections` | - |
| `names` | list[str] | Expected section names, in order | - |

#### Instructions

1. If the section names are not equal to `names`, raise `ValueError` with the expected names and the found names.
2. Return a dict of the text under each name.

### `parse_paragraph`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `body` | str | Text under a header | - |
| `name` | str | Section name, for the message | - |

#### Instructions

1. Set the paragraph to `one_line(body)`.
2. If the paragraph is empty, raise `ValueError` with `name`.
3. Return the paragraph.

### `parse_bullets`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `body` | str | Text under a header | - |
| `name` | str | Section name, for the message | - |

#### Instructions

1. For each line that is not empty:
   1. If the line does not start with `- `, raise `ValueError` with `name` and the line.
   2. Add the line without `- ` to the items.
2. If the items are only `NONE_ITEM`, return an empty list.
3. Return the items.

### `render_bullets`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `items` | list[str] | Bullet texts | - |

#### Instructions

1. If `items` is empty, return `- None.`.
2. Return one `- ` line for each item.

### `parse_table`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `body` | str | Text under a header | - |
| `headers` | list[str] | Expected column names | - |
| `name` | str | Section name, for the message | - |

#### Instructions

1. Get the lines that are not empty. If a line does not start with `|`, raise `ValueError`.
2. If the cells of the first line are not equal to `headers`, raise `ValueError`.
3. If the second line is not a separator line, raise `ValueError`.
4. For each other line:
   1. Split the line into cells with `_split_row`.
   2. If the number of cells is not equal to the number of `headers`, raise `ValueError`.
5. Return the rows.

### `render_table`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `headers` | list[str] | Column names | - |
| `rows` | list[list[str]] | Cell texts | - |

#### Instructions

1. Write the header line and a `---` separator line.
2. Write one line for each row, with each cell written by `_escape`.
3. Return the lines.

### `match_line`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `pattern` | re.Pattern[str] | Pattern of the line | - |
| `line` | str | Line text | - |
| `name` | str | Section name, for the message | - |
| `form` | str | Expected form of the line, for the message | - |

#### Instructions

1. If `line` does not fully match `pattern`, raise `ValueError` with `name`, `line` and `form`.
2. Return the groups of the match.

### `no_preamble`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `preamble` | str | Text before the first header | - |
| `where` | str | Name of the part, for the message | - |

#### Instructions

1. If `preamble` has text, raise `ValueError` with `where` and the text.

### `split_list`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | Ids separated by commas, or `-` for no ids | - |

#### Instructions

1. If `text` is `-` or empty, return an empty list.
2. Return the parts between the commas, without spaces at the start and at the end.

### `_split_row`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `line` | str | One table line | - |

#### Instructions

1. Remove the `|` at the start and at the end of `line`.
2. Split the line at each `|` that does not follow a `\`.
3. Change each `\|` back to `|`, and remove the spaces at the start and at the end of each cell.
4. Return the cells.

### `_escape`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `cell` | str | Cell text | - |

#### Instructions

1. Return `cell` with each `|` changed to `\|`.
