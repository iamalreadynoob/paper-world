"""The format of ``IDEA.md``.

The data keys are ``title``, ``metadata``, ``problem``, ``goal``,
``in_scope``, ``out_of_scope``, ``constraints``, ``key_concepts``,
``open_questions`` and ``criteria``. The model gives all keys except
``metadata``. The code writes ``metadata`` with
``paperworld.formats.metadata``. The criteria tell what a useful paper
shows; the other documents refer to them by id (``C1``, ``C2``, ...). The
parser reads only the format version ``FORMAT_VERSION``.
"""

from __future__ import annotations

import re

from paperworld.errors import FormatError
from paperworld.formats import metadata
from paperworld.formats.markdown import (
    expect_sections,
    match_line,
    no_preamble,
    parse_bullets,
    parse_paragraph,
    parse_title,
    render_bullets,
    split_frontmatter,
    split_sections,
)
from paperworld.formats.schema import check_schema, text, text_list

FILE_NAME: str = "IDEA.md"
FORMAT_VERSION: int = 1
SECTIONS: list[str] = [
    "Metadata",
    "Problem",
    "Goal",
    "Scope",
    "Constraints",
    "Key concepts",
    "Open questions",
    "Evaluation criteria",
]
SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "title",
        "problem",
        "goal",
        "in_scope",
        "out_of_scope",
        "constraints",
        "key_concepts",
        "open_questions",
        "criteria",
    ],
    "properties": {
        "title": text(200),
        "problem": text(),
        "goal": text(),
        "in_scope": text_list(1),
        "out_of_scope": text_list(1),
        "constraints": text_list(),
        "key_concepts": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["term", "definition"],
                "properties": {"term": text(), "definition": text()},
            },
        },
        "open_questions": text_list(),
        "criteria": {
            "type": "array",
            "minItems": 3,
            "maxItems": 7,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["id", "name", "description"],
                "properties": {
                    "id": {"type": "string", "pattern": r"^C\d+$"},
                    "name": text(),
                    "description": text(),
                },
            },
        },
    },
}
CONCEPT_LINE: re.Pattern[str] = re.compile(r"\*\*(.+?)\*\*: (.+)")
CRITERION_LINE: re.Pattern[str] = re.compile(r"\*\*(C\d+)\*\* ([^:]+): (.+)")


def criteria_ids(data: dict) -> list[str]:
    """Return the ids of the criteria.

    Args:
        data: Idea data.
    """
    return [criterion["id"] for criterion in data.get("criteria", [])]


def check(data: dict) -> list[str]:
    """Return the errors of idea data.

    Args:
        data: Idea data, with or without ``metadata``.

    Returns:
        One message for each error; an empty list when the data is correct.
    """
    errors = check_schema({key: value for key, value in data.items() if key != "metadata"}, SCHEMA)
    if errors:
        return errors
    ids = criteria_ids(data)
    expected = [f"C{number}" for number in range(1, len(ids) + 1)]
    if ids != expected:
        errors.append(
            f"criteria ids must be {', '.join(expected)} in order; found {', '.join(ids)}"
        )
    for criterion in data["criteria"]:
        if ":" in criterion["name"]:
            errors.append(f"criterion {criterion['id']}: the name must not contain ':'")
    for concept in data["key_concepts"]:
        if "**" in concept["term"]:
            errors.append(f"key concept {concept['term']!r}: the term must not contain '**'")
    return errors


def render(data: dict) -> str:
    """Write idea data as ``IDEA.md`` text.

    Args:
        data: Idea data, with ``metadata``.
    """
    parts = [
        f"# {data['title']}",
        "## Metadata",
        metadata.render(data["metadata"]),
        "## Problem",
        data["problem"],
        "## Goal",
        data["goal"],
        "## Scope",
        "### In scope",
        render_bullets(data["in_scope"]),
        "### Out of scope",
        render_bullets(data["out_of_scope"]),
        "## Constraints",
        render_bullets(data["constraints"]),
        "## Key concepts",
        render_bullets([f"**{c['term']}**: {c['definition']}" for c in data["key_concepts"]]),
        "## Open questions",
        render_bullets(data["open_questions"]),
        "## Evaluation criteria",
        render_bullets(
            [f"**{c['id']}** {c['name']}: {c['description']}" for c in data["criteria"]]
        ),
    ]
    return "\n\n".join(parts) + "\n"


def parse(text: str) -> dict:
    """Read ``IDEA.md`` text into idea data.

    Args:
        text: ``IDEA.md`` text.

    Raises:
        FormatError: The text does not obey the format.
    """
    try:
        _, body = split_frontmatter(text)
        title, rest = parse_title(body, "")
        preamble, sections = split_sections(rest, 2)
        no_preamble(preamble, FILE_NAME)
        part = expect_sections(sections, SECTIONS)
        scope_preamble, scope_sections = split_sections(part["Scope"], 3)
        no_preamble(scope_preamble, "section 'Scope'")
        scope = expect_sections(scope_sections, ["In scope", "Out of scope"])
        concepts = []
        for item in parse_bullets(part["Key concepts"], "Key concepts"):
            term, definition = match_line(
                CONCEPT_LINE, item, "Key concepts", "**term**: definition"
            )
            concepts.append({"term": term, "definition": definition})
        criteria = []
        for item in parse_bullets(part["Evaluation criteria"], "Evaluation criteria"):
            cid, name, description = match_line(
                CRITERION_LINE, item, "Evaluation criteria", "**C1** name: description"
            )
            criteria.append({"id": cid, "name": name.strip(), "description": description})
        data = {
            "title": title,
            "metadata": metadata.parse(part["Metadata"], FORMAT_VERSION),
            "problem": parse_paragraph(part["Problem"], "Problem"),
            "goal": parse_paragraph(part["Goal"], "Goal"),
            "in_scope": parse_bullets(scope["In scope"], "In scope"),
            "out_of_scope": parse_bullets(scope["Out of scope"], "Out of scope"),
            "constraints": parse_bullets(part["Constraints"], "Constraints"),
            "key_concepts": concepts,
            "open_questions": parse_bullets(part["Open questions"], "Open questions"),
            "criteria": criteria,
        }
    except ValueError as error:
        raise FormatError(FILE_NAME, [str(error)]) from error
    errors = check(data)
    if errors:
        raise FormatError(FILE_NAME, errors)
    return data
