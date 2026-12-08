# `textui.py`

Format text tables and cards for the shell output.

- A card is a box with round corners. It has a header, sections with a heading, and a footer.
- With colors, the border has the paper color of the logo, and the headings have the ring color.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `MAX_CELL` | int | Largest number of characters in one table cell | `60` |
| `MIN_CARD_WIDTH` | int | Smallest width of a card, in characters | `40` |
| `MAX_CARD_WIDTH` | int | Largest width of a card, in characters | `80` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `shorten` | public | str | Cut a text to a width, with an ellipsis at the end |
| `format_table` | public | str | Format rows as a text table with aligned columns |
| `card_width` | public | int | Return the card width for the terminal |
| `format_card` | public | str | Format a header, sections and a footer as a card with a border |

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

### `card_width`

#### Arguments

None.

#### Instructions

1. Get the number of columns of the terminal with `shutil.get_terminal_size`.
2. Return the number of columns, but not less than `MIN_CARD_WIDTH` and not more than `MAX_CARD_WIDTH`.

### `format_card`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `header` | list[str] | Header texts. The first text is the title | - |
| `sections` | list[tuple[str, list[tuple[str, str]]]] | Each section: its heading, and its items. An item is a marker, for example `• `, and a text | - |
| `footer` | str | Footer text; an empty text gives no footer | - |
| `width` | int | Width of the card, in characters | - |
| `color` | bool | True to add terminal colors | - |

#### Instructions

1. Set the text width to `width` - 4: the border and one space on each side.
2. Wrap each header text to the text width with `textwrap.wrap`.
3. For each section:
   1. Write the heading in uppercase letters.
   2. Wrap the text of each item to the text width, less the length of the marker. Put the marker before the first line, and the same number of spaces before the other lines.
   3. Put one empty line between two sections.
4. Wrap the footer to the text width.
5. Write the card from the top:
   1. The top border: `╭`, `─` for the full width, `╮`.
   2. The header lines, then a separator line: `├`, `─`, `┤`.
   3. The section lines.
   4. If the footer is not empty, a separator line, then the footer lines.
   5. The bottom border: `╰`, `─`, `╯`.
6. Write each text line as `│`, one space, the text with spaces to the text width, one space and `│`.
7. If `color` is true, add the colors after the spaces, so that the colors do not change the alignment:
   1. Show the border in the color of `#` in `paperworld.banner.COLORS`.
   2. Show the title in bold, and the other header lines dim.
   3. Show each heading in bold, in the color of `r` in `paperworld.banner.COLORS`.
8. Return the lines as one text.
