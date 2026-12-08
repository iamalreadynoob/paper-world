"""Read and write the Markdown parts that all documents use.

The parts are front matter, a title line, sections, bullet lists,
paragraphs and tables. A read function raises ``ValueError`` with a clear
message when the text does not obey the structure. An empty list is written
as the one bullet ``- None.``.
"""

from __future__ import annotations

import re
from typing import Any

import yaml

NONE_ITEM: str = "None."


def one_line(text: str) -> str:
    """Change each group of whitespace to one space.

    Args:
        text: Text.

    >>> one_line("  two\\n lines ")
    'two lines'
    """
    return re.sub(r"\s+", " ", text).strip()


def flatten_text(value: Any) -> Any:
    """Apply ``one_line`` to each string in nested data.

    Args:
        value: String, list, dict or other value.

    Returns:
        A copy of the value with each string on one line.
    """
    if isinstance(value, str):
        return one_line(value)
    if isinstance(value, list):
        return [flatten_text(item) for item in value]
    if isinstance(value, dict):
        return {key: flatten_text(item) for key, item in value.items()}
    return value


def split_frontmatter(text: str) -> tuple[dict, str]:
    """Split a text into YAML front matter and body.

    Args:
        text: Document text.

    Returns:
        The front matter (empty when there is none) and the body.

    Raises:
        ValueError: The front matter has no end line, or is not a mapping.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            try:
                meta = yaml.safe_load("\n".join(lines[1:index])) or {}
            except yaml.YAMLError as error:
                raise ValueError(f"front matter is not valid YAML: {error}") from error
            if not isinstance(meta, dict):
                raise ValueError("front matter must be a mapping of keys and values")
            return meta, "\n".join(lines[index + 1 :])
    raise ValueError("front matter has no closing '---' line")


def join_frontmatter(meta: dict, body: str) -> str:
    """Write YAML front matter before a body.

    Args:
        meta: Front matter values, in order.
        body: Document body.
    """
    dumped = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=10_000)
    return f"---\n{dumped}---\n\n{body}"


def parse_title(text: str, prefix: str) -> tuple[str, str]:
    """Read the ``#`` title line and return the title and the rest.

    Args:
        text: Document body.
        prefix: Text that the title must start with, for example ``"Idea: "``.

    Raises:
        ValueError: The first line is not the expected title line.
    """
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if not line.strip():
            continue
        start = "# " + prefix
        if not line.startswith(start) or not line[len(start) :].strip():
            raise ValueError(f"the first line must be '{start}<title>'")
        return one_line(line[len(start) :]), "\n".join(lines[index + 1 :])
    raise ValueError(f"the document is empty; the first line must be '# {prefix}<title>'")


def split_sections(text: str, level: int) -> tuple[str, list[tuple[str, str]]]:
    """Split a text at the headers of one level.

    Args:
        text: Text.
        level: Header level, for example 2 for ``##``.

    Returns:
        The text before the first header, and the header names with the text
        under each header.
    """
    marker = "#" * level + " "
    preamble: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    for line in text.splitlines():
        if line.startswith(marker):
            sections.append((line[len(marker) :].strip(), []))
        elif sections:
            sections[-1][1].append(line)
        else:
            preamble.append(line)
    return "\n".join(preamble), [(name, "\n".join(body)) for name, body in sections]


def expect_sections(sections: list[tuple[str, str]], names: list[str]) -> dict[str, str]:
    """Check the section names and their order.

    Args:
        sections: Sections from ``split_sections``.
        names: Expected section names, in order.

    Returns:
        The text under each name.

    Raises:
        ValueError: The names or their order are not correct.
    """
    found = [name for name, _ in sections]
    if found != names:
        raise ValueError(f"the sections must be {names}, in this order; found {found}")
    return dict(sections)


def parse_paragraph(body: str, name: str) -> str:
    """Read a paragraph that is not empty.

    Args:
        body: Text under a header.
        name: Section name, for the message.

    Raises:
        ValueError: The section is empty.
    """
    paragraph = one_line(body)
    if not paragraph:
        raise ValueError(f"section '{name}' is empty")
    return paragraph


def parse_bullets(body: str, name: str) -> list[str]:
    """Read a bullet list.

    Args:
        body: Text under a header.
        name: Section name, for the message.

    Returns:
        The bullet texts, or an empty list for ``- None.``.

    Raises:
        ValueError: A line is not a bullet.
    """
    items = []
    for line in body.splitlines():
        if not line.strip():
            continue
        if not line.startswith("- "):
            raise ValueError(f"section '{name}': each line must start with '- ': {line!r}")
        items.append(one_line(line[2:]))
    if items == [NONE_ITEM]:
        return []
    return items


def render_bullets(items: list[str]) -> str:
    """Write a bullet list.

    Args:
        items: Bullet texts.

    >>> render_bullets([])
    '- None.'
    """
    if not items:
        return f"- {NONE_ITEM}"
    return "\n".join(f"- {item}" for item in items)


def parse_table(body: str, headers: list[str], name: str) -> list[list[str]]:
    """Read a table with known column names.

    Args:
        body: Text under a header.
        headers: Expected column names.
        name: Section name, for the message.

    Returns:
        The cell texts of each row, without the header line.

    Raises:
        ValueError: The table does not have the expected form.
    """
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    for line in lines:
        if not line.startswith("|"):
            raise ValueError(f"section '{name}': each line must be a table line: {line!r}")
    if len(lines) < 2:
        raise ValueError(f"section '{name}': the table needs a header line and a separator line")
    if _split_row(lines[0]) != headers:
        raise ValueError(f"section '{name}': the table columns must be {headers}")
    if not all(re.fullmatch(r":?-{3,}:?", cell) for cell in _split_row(lines[1])):
        raise ValueError(f"section '{name}': the second table line must be a separator line")
    rows = []
    for line in lines[2:]:
        cells = _split_row(line)
        if len(cells) != len(headers):
            raise ValueError(f"section '{name}': each row needs {len(headers)} cells: {line!r}")
        rows.append(cells)
    return rows


def render_table(headers: list[str], rows: list[list[str]]) -> str:
    """Write a table.

    Args:
        headers: Column names.
        rows: Cell texts.
    """
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(_escape(cell) for cell in row) + " |" for row in rows)
    return "\n".join(lines)


def match_line(pattern: re.Pattern[str], line: str, name: str, form: str) -> tuple[str, ...]:
    """Read the groups of one line that must match a pattern.

    Args:
        pattern: Pattern of the line.
        line: Line text.
        name: Section name, for the message.
        form: Expected form of the line, for the message.

    Returns:
        The groups of the match.

    Raises:
        ValueError: The line does not match the pattern.
    """
    match = pattern.fullmatch(line)
    if match is None:
        raise ValueError(f"section '{name}': {line!r} must have the form {form}")
    return match.groups()


def no_preamble(preamble: str, where: str) -> None:
    """Make sure that no text comes before the first header of a part.

    Args:
        preamble: Text before the first header.
        where: Name of the part, for the message.

    Raises:
        ValueError: The preamble has text.
    """
    if preamble.strip():
        raise ValueError(
            f"{where}: unexpected text before the first header: {one_line(preamble)!r}"
        )


def split_list(text: str) -> list[str]:
    """Read a list of ids separated by commas.

    Args:
        text: Ids separated by commas, or ``-`` for no ids.

    >>> split_list("C1, C3"), split_list("-")
    (['C1', 'C3'], [])
    """
    text = text.strip()
    if text in ("", "-"):
        return []
    return [part.strip() for part in text.split(",") if part.strip()]


def _split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells = re.split(r"(?<!\\)\|", line)
    return [cell.replace("\\|", "|").strip() for cell in cells]


def _escape(cell: str) -> str:
    return cell.replace("|", "\\|")
