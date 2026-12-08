"""Format text tables and cards for the shell output.

A card is a box with round corners. It has a header, sections with a
heading, and a footer. With colors, the border has the paper color of the
logo, and the headings have the ring color.
"""

import re
import shutil
import textwrap

from paperworld import banner

MAX_CELL: int = 60
MIN_CARD_WIDTH: int = 40
MAX_CARD_WIDTH: int = 80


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


def card_width() -> int:
    """Return the card width for the terminal.

    Returns:
        The number of columns of the terminal, from ``MIN_CARD_WIDTH`` to
        ``MAX_CARD_WIDTH``.
    """
    columns = shutil.get_terminal_size().columns
    return max(MIN_CARD_WIDTH, min(columns, MAX_CARD_WIDTH))


def format_card(
    header: list[str],
    sections: list[tuple[str, list[tuple[str, str]]]],
    footer: str,
    width: int,
    color: bool,
) -> str:
    """Format a header, sections and a footer as a card with a border.

    Args:
        header: Header texts. The first text is the title.
        sections: Each section: its heading, and its items. An item is a
            marker, for example ``"• "``, and a text.
        footer: Footer text; an empty text gives no footer.
        width: Width of the card, in characters.
        color: True to add terminal colors.

    Returns:
        The card lines as one text.
    """
    inner = width - 4

    def paint(text: str, code: str) -> str:
        return f"\x1b[{code}m{text}\x1b[0m" if color else text

    red, green, blue = banner.COLORS["#"]
    border = f"38;2;{red};{green};{blue}"
    red, green, blue = banner.COLORS["r"]
    heading = f"1;38;2;{red};{green};{blue}"

    def row(text: str, code: str = "") -> str:
        padded = text.ljust(inner)
        if code:
            padded = paint(padded, code)
        side = paint("│", border)
        return f"{side} {padded} {side}"

    def rule(left: str, right: str) -> str:
        return paint(left + "─" * (width - 2) + right, border)

    lines = [rule("╭", "╮")]
    for index, text in enumerate(header):
        code = "1" if index == 0 else "2"
        lines.extend(row(part, code) for part in textwrap.wrap(text, inner))
    lines.append(rule("├", "┤"))
    for index, (name, items) in enumerate(sections):
        if index > 0:
            lines.append(row(""))
        lines.append(row(name.upper(), heading))
        for marker, text in items:
            parts = textwrap.wrap(text, inner - len(marker)) or [""]
            lines.append(row(marker + parts[0]))
            lines.extend(row(" " * len(marker) + part) for part in parts[1:])
    if footer:
        lines.append(rule("├", "┤"))
        lines.extend(row(part) for part in textwrap.wrap(footer, inner))
    lines.append(rule("╰", "╯"))
    return "\n".join(lines)
