"""Format text tables for the shell output."""

import re

MAX_CELL: int = 60


def shorten(text: str, width: int) -> str:
    """Cut a text to a width, with an ellipsis at the end.

    Args:
        text: Text to cut.
        width: Largest number of characters.

    Returns:
        The text on one line, with ``width`` characters or fewer.

    >>> shorten("a  long\\ntext", 6)
    'a lon…'
    """
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= width:
        return text
    return text[: width - 1] + "…"


def format_table(headers: list[str], rows: list[list[str]]) -> str:
    """Format rows as a text table with aligned columns.

    Args:
        headers: Column names.
        rows: Cell texts, one list for each row.

    Returns:
        The table as one text, with a header line and a line of dashes.
    """
    cells = [[shorten(str(cell), MAX_CELL) for cell in row] for row in rows]
    widths = [len(header) for header in headers]
    for row in cells:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))

    def line(values: list[str]) -> str:
        return "  ".join(
            value.ljust(width) for value, width in zip(values, widths, strict=False)
        ).rstrip()

    lines = [line(headers), line(["-" * width for width in widths])]
    lines.extend(line(row) for row in cells)
    return "\n".join(lines)
