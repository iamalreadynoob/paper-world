# `banner.py`

Make the header that the shell shows when it starts.

- The logo is a pixel art purple document with an orbital ring.
- The title `PAPER WORLD` is pixel art next to the logo, in two words, one above the other.
- Below the logo and the title, the header shows the version, the author and the release date.
- Each line of text shows two rows of pixels, with half block characters.
- The colors are 24-bit terminal colors. Without colors, the pixel art keeps its shape.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `PIXELS` | list[str] | Rows of the logo, from the top. Each character is one pixel: `.` is empty, the other characters are keys of `COLORS` | 14 rows of 24 pixels |
| `COLORS` | dict[str, tuple[int, int, int]] | Red, green and blue value of each pixel kind: `#` paper, `d` fold and text lines, `r` ring | `{"#": (157, 92, 230), "d": (75, 31, 122), "r": (224, 195, 255)}` |
| `FONT` | dict[str, list[str]] | Pixel rows of each title letter, 5 rows of 5 pixels. `#` is a pixel, `.` is empty | The letters of `PAPER WORLD` |
| `TITLE` | list[tuple[str, str, int]] | Each title word, its pixel kind in `COLORS`, and its first row in the logo rows | `[("PAPER", "#", 1), ("WORLD", "r", 8)]` |
| `GAP` | int | Number of empty pixel columns between the logo and the title | `4` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `use_color` | public | bool | Tell if the header can use terminal colors |
| `title_pixels` | public | list[str] | Write the title words as pixel rows, with the same number of rows as the logo |
| `render_pixels` | public | list[str] | Write pixel rows as lines of half block characters |
| `render_banner` | public | str | Write the header: the logo and the title, with the version, author and release date below |
| `_cell` | private | str | Write one character that shows two pixels, one above the other |

### `use_color`

#### Arguments

None.

#### Instructions

1. Return true when the standard output is a terminal and the environment variable `NO_COLOR` is not set.

### `title_pixels`

#### Arguments

None.

#### Instructions

1. Make one empty row for each row of `PIXELS`.
2. For each word, pixel kind and first row in `TITLE`:
   1. For each of the 5 font rows, join the `FONT` rows of the letters, with one empty pixel between two letters.
   2. Write the pixels of the word in the pixel kind, from the first row down.
3. Make all rows as long as the longest row, with empty pixels at the end.
4. Return the rows.

### `render_pixels`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `rows` | list[str] | Pixel rows, from the top. The number of rows is even, and all rows have the same length | - |
| `color` | bool | True to add terminal colors | - |

#### Instructions

1. For each pair of rows in `rows`, from the top:
   1. Write one line with `_cell` for each column, with the pixel of the upper row and the pixel of the lower row.
   2. Remove the spaces at the end of the line.
2. Return the lines.

### `render_banner`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `color` | bool | True to add terminal colors | - |

#### Instructions

1. Put the rows of `title_pixels` after the rows of `PIXELS`, with `GAP` empty pixels between them.
2. Get the lines of the logo and the title from `render_pixels`.
3. Add an empty line.
4. Add one line for each section: `Version` with `paperworld.__version__`, `Author` with `paperworld.__author__`, and `Released` with `paperworld.__release_date__`.
   1. Align the values in one column. If `color` is true, show the section names in the color of the ring.
5. Return the lines as one text.

### `_cell`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `top` | str | Pixel of the upper row | - |
| `bottom` | str | Pixel of the lower row | - |
| `color` | bool | True to add terminal colors | - |

#### Instructions

1. If the two pixels are empty, return a space.
2. If `color` is false:
   1. Return `█` when the two pixels are not empty, `▀` when only `top` is not empty, and `▄` when only `bottom` is not empty.
3. If only one pixel is not empty, return `▀` or `▄` in the color of that pixel.
4. If the two pixels have the same color, return `█` in that color.
5. Otherwise, return `▀` in the color of `top`, on the background color of `bottom`.
6. End each colored character with the terminal reset code.
