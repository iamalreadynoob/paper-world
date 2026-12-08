"""The format of ``ACTIONS.md``.

The data keys are ``synthesis``, ``actions``, ``conflicts``, ``not_used`` and
``metadata``. The model gives the keys of ``SCHEMA``. The code writes
``metadata`` with ``paperworld.formats.metadata``. The title is always
``Actions``. The actions are in the ``Action Space`` section. The parser
reads only the format version ``FORMAT_VERSION``.
A synthesis item has a ``text`` and a list of ``sources``. An action has an
``id``, a ``title``, a ``priority``, an ``effort``, lists of ``criteria`` and
``sources``, a ``why``, a ``how`` and a ``comment``. A not-used item has a
``paper_id`` and a ``reason``.
"""

from __future__ import annotations

import re
from typing import Any

from paperworld.errors import FormatError
from paperworld.formats import metadata
from paperworld.formats.markdown import (
    expect_sections,
    match_line,
    no_preamble,
    parse_bullets,
    parse_title,
    render_bullets,
    split_frontmatter,
    split_list,
    split_sections,
)
from paperworld.formats.schema import PAPER_ID, check_schema, text, text_list

FILE_NAME: str = "ACTIONS.md"
FORMAT_VERSION: int = 1
TITLE: str = "Actions"
SECTIONS: list[str] = ["Metadata", "Synthesis", "Action Space", "Conflicts", "Not used"]
FIELDS: list[tuple[str, str]] = [
    ("Priority", "priority"),
    ("Effort", "effort"),
    ("Criteria", "criteria"),
    ("Sources", "sources"),
    ("Why", "why"),
    ("How", "how"),
    ("Comment", "comment"),
]
PRIORITIES: tuple[str, ...] = ("high", "medium", "low")
EFFORTS: tuple[str, ...] = ("S", "M", "L")
MAX_SYNTHESIS: int = 10
_IDS: dict = {"type": "array", "minItems": 1, "items": {"type": "string", "pattern": PAPER_ID}}
SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["synthesis", "actions", "conflicts", "not_used"],
    "properties": {
        "synthesis": {
            "type": "array",
            "minItems": 1,
            "maxItems": MAX_SYNTHESIS,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["text", "sources"],
                "properties": {"text": text(), "sources": _IDS},
            },
        },
        "actions": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["id", "title", *[key for _, key in FIELDS]],
                "properties": {
                    "id": {"type": "string", "pattern": r"^A\d+$"},
                    "title": text(),
                    "priority": {"type": "string", "enum": list(PRIORITIES)},
                    "effort": {"type": "string", "enum": list(EFFORTS)},
                    "criteria": {
                        "type": "array",
                        "items": {"type": "string", "pattern": r"^C\d+$"},
                    },
                    "sources": _IDS,
                    "why": text(),
                    "how": text(),
                    "comment": text(),
                },
            },
        },
        "conflicts": text_list(),
        "not_used": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["paper_id", "reason"],
                "properties": {
                    "paper_id": {"type": "string", "pattern": PAPER_ID},
                    "reason": text(),
                },
            },
        },
    },
}
SYNTHESIS_LINE: re.Pattern[str] = re.compile(r"(.+) \[([^\[\]]+)\]")
ACTION_HEADER: re.Pattern[str] = re.compile(r"(A\d+): (.+)")


def check(
    data: dict,
    criteria_ids: list[str] | None = None,
    source_ids: list[str] | None = None,
    known_ids: list[str] | None = None,
) -> list[str]:
    """Return the errors of action data.

    Args:
        data: Action data, with or without ``metadata``.
        criteria_ids: Criterion ids of ``IDEA.md``, or None to skip the check.
        source_ids: Ids of the papers with the verdict ``adopt`` or ``maybe``,
            or None to skip the check.
        known_ids: Ids of all evaluated papers, or None to skip the check.

    Returns:
        One message for each error; an empty list when the data is correct.
    """
    errors = check_schema({key: value for key, value in data.items() if key != "metadata"}, SCHEMA)
    if errors:
        return errors
    ids = [action["id"] for action in data["actions"]]
    expected = [f"A{number}" for number in range(1, len(ids) + 1)]
    if ids != expected:
        errors.append(f"action ids must be {', '.join(expected)} in order; found {', '.join(ids)}")
    for index, item in enumerate(data["synthesis"]):
        if item["text"].endswith("]"):
            errors.append(f"synthesis[{index}]: the text must not end with ']'")
        if source_ids is not None:
            errors.extend(
                f"synthesis[{index}]: {source} is not a paper with the verdict adopt or maybe"
                for source in item["sources"]
                if source not in source_ids
            )
    for action in data["actions"]:
        if criteria_ids is not None:
            errors.extend(
                f"{action['id']}: unknown criterion {criterion}"
                for criterion in action["criteria"]
                if criterion not in criteria_ids
            )
        if source_ids is not None:
            errors.extend(
                f"{action['id']}: {source} is not a paper with the verdict adopt or maybe"
                for source in action["sources"]
                if source not in source_ids
            )
    if known_ids is not None:
        errors.extend(
            f"not_used: {item['paper_id']} is not an evaluated paper"
            for item in data["not_used"]
            if item["paper_id"] not in known_ids
        )
    return errors


def render(data: dict) -> str:
    """Write action data as ``ACTIONS.md`` text.

    Args:
        data: Action data, with ``metadata``.
    """
    synthesis = render_bullets(
        [f"{item['text']} [{', '.join(item['sources'])}]" for item in data["synthesis"]]
    )
    actions = []
    for action in data["actions"]:
        bullets = []
        for label, key in FIELDS:
            value = action[key]
            if isinstance(value, list):
                value = ", ".join(value) or "-"
            bullets.append(f"{label}: {value}")
        actions.append(f"### {action['id']}: {action['title']}\n\n{render_bullets(bullets)}")
    parts = [
        f"# {TITLE}",
        "## Metadata",
        metadata.render(data["metadata"]),
        "## Synthesis",
        synthesis,
        "## Action Space",
        *actions,
        "## Conflicts",
        render_bullets(data["conflicts"]),
        "## Not used",
        render_bullets([f"{item['paper_id']}: {item['reason']}" for item in data["not_used"]]),
    ]
    return "\n\n".join(parts) + "\n"


def parse(text: str) -> dict:
    """Read ``ACTIONS.md`` text into action data.

    Args:
        text: ``ACTIONS.md`` text.

    Raises:
        FormatError: The text does not obey the format.
    """
    try:
        _, body = split_frontmatter(text)
        title, rest = parse_title(body, "")
        if title != TITLE:
            raise ValueError(f"the first line must be '# {TITLE}'")
        preamble, sections = split_sections(rest, 2)
        no_preamble(preamble, FILE_NAME)
        part = expect_sections(sections, SECTIONS)
        synthesis = []
        for item in parse_bullets(part["Synthesis"], "Synthesis"):
            finding, sources = match_line(SYNTHESIS_LINE, item, "Synthesis", "finding [id, id]")
            synthesis.append({"text": finding, "sources": split_list(sources)})
        action_preamble, action_sections = split_sections(part["Action Space"], 3)
        no_preamble(action_preamble, "section 'Action Space'")
        actions = []
        labels = [label for label, _ in FIELDS]
        for header, action_body in action_sections:
            aid, action_title = match_line(ACTION_HEADER, header, "Action Space", "A1: title")
            bullets = parse_bullets(action_body, header)
            found = [bullet.split(": ", 1)[0] for bullet in bullets]
            if found != labels or any(": " not in bullet for bullet in bullets):
                raise ValueError(
                    f"action {aid}: the bullets must be {labels}, each as 'Label: value'"
                )
            action: dict[str, Any] = {"id": aid, "title": action_title}
            for (_, key), bullet in zip(FIELDS, bullets, strict=True):
                value = bullet.split(": ", 1)[1]
                action[key] = split_list(value) if key in ("criteria", "sources") else value
            actions.append(action)
        not_used = []
        for item in parse_bullets(part["Not used"], "Not used"):
            if ": " not in item:
                raise ValueError(f"section 'Not used': {item!r} must have the form id: reason")
            paper_id, reason = item.split(": ", 1)
            not_used.append({"paper_id": paper_id, "reason": reason})
        data = {
            "synthesis": synthesis,
            "actions": actions,
            "conflicts": parse_bullets(part["Conflicts"], "Conflicts"),
            "not_used": not_used,
            "metadata": metadata.parse(part["Metadata"], FORMAT_VERSION),
        }
    except ValueError as error:
        raise FormatError(FILE_NAME, [str(error)]) from error
    errors = check(data)
    if errors:
        raise FormatError(FILE_NAME, errors)
    return data
