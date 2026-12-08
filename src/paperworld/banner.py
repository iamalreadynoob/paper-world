"""Make the header that the shell shows when it starts.

The logo is a pixel art purple document with an orbital ring. The title
``PAPER WORLD`` is pixel art next to the logo, in two words, one above the
other. Below the logo and the title, the header shows the version, the author
and the release date. Each line of text shows two rows of pixels, with half
block characters. The colors are 24-bit terminal colors. Without colors, the
pixel art keeps its shape.
"""

from __future__ import annotations

import os
import sys

import paperworld

PIXELS: list[str] = [
    "......#########d........",
    "......#########dd.......",
    "......#########ddd......",
    "......############......",
    "......##dddddddd##......",
    "......############......",
    "...rrr##dddddd####rrr...",
    ".rr...############...rr.",
    "rr....##dddddddd##....rr",
    ".rr...############...rr.",
    "...rrrrrrrrrrrrrrrrrr...",
    "......##dddddd####......",
    "......############......",
    "......############......",
]
COLORS: dict[str, tuple[int, int, int]] = {
    "#": (157, 92, 230),
    "d": (75, 31, 122),
    "r": (224, 195, 255),
}
FONT: dict[str, list[str]] = {
    "A": [".###.", "#...#", "#####", "#...#", "#...#"],
    "D": ["####.", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "####.", "#....", "#####"],
    "L": ["#....", "#....", "#....", "#....", "#####"],
    "O": [".###.", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "####.", "#....", "#...."],
    "R": ["####.", "#...#", "####.", "#..#.", "#...#"],
    "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
}
TITLE: list[tuple[str, str, int]] = [("PAPER", "#", 1), ("WORLD", "r", 8)]
GAP: int = 4


def use_color() -> bool:
    """Tell if the header can use terminal colors.

    Returns:
        True when the standard output is a terminal and ``NO_COLOR`` is not set.
    """
    return sys.stdout.isatty() and "NO_COLOR" not in os.environ


def title_pixels() -> list[str]:
    """Write the title words as pixel rows, with the same number of rows as the logo.

    Returns:
        Pixel rows of the title, all with the same length.
    """
    rows = ["" for _ in PIXELS]
    for word, kind, first in TITLE:
        for offset in range(5):
            line = ".".join(FONT[letter][offset] for letter in word)
            rows[first + offset] = line.replace("#", kind)
    width = max(len(row) for row in rows)
    return [row.ljust(width, ".") for row in rows]


def render_pixels(rows: list[str], color: bool) -> list[str]:
    """Write pixel rows as lines of half block characters.

    Args:
        rows: Pixel rows, from the top. The number of rows is even, and all
            rows have the same length.
        color: True to add terminal colors.

    Returns:
        One line for each pair of pixel rows, from the top.
    """
    lines = []
    for upper, lower in zip(rows[::2], rows[1::2], strict=True):
        cells = (_cell(top, bottom, color) for top, bottom in zip(upper, lower, strict=True))
        lines.append("".join(cells).rstrip())
    return lines


def render_banner(color: bool) -> str:
    """Write the header: the logo and the title, with the version, author and release date below.

    Args:
        color: True to add terminal colors.

    Returns:
        The header lines as one text.
    """
    space = "." * GAP
    rows = [logo + space + title for logo, title in zip(PIXELS, title_pixels(), strict=True)]
    lines = render_pixels(rows, color)
    lines.append("")
    sections = [
        ("Version", paperworld.__version__),
        ("Author", paperworld.__author__),
        ("Released", paperworld.__release_date__),
    ]
    width = max(len(name) for name, _ in sections) + 2
    for name, value in sections:
        label = name.ljust(width)
        if color:
            red, green, blue = COLORS["r"]
            label = f"\x1b[38;2;{red};{green};{blue}m{label}\x1b[0m"
        lines.append(f"{label}{value}")
    return "\n".join(lines)


def _cell(top: str, bottom: str, color: bool) -> str:
    """Write one character that shows two pixels, one above the other.

    Args:
        top: Pixel of the upper row.
        bottom: Pixel of the lower row.
        color: True to add terminal colors.

    Returns:
        A space, or a half or full block, with its color codes when ``color`` is true.
    """
    if top == "." and bottom == ".":
        return " "
    full = top != "." and bottom != "."
    char = "█" if full else ("▀" if top != "." else "▄")
    if not color:
        return char
    if not full or top == bottom:
        red, green, blue = COLORS[top if top != "." else bottom]
        return f"\x1b[38;2;{red};{green};{blue}m{char}\x1b[0m"
    fg = ";".join(str(value) for value in COLORS[top])
    bg = ";".join(str(value) for value in COLORS[bottom])
    return f"\x1b[38;2;{fg}m\x1b[48;2;{bg}m▀\x1b[0m"
