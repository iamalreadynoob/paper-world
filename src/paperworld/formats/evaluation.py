"""The format of ``EVALUATION.md``.

The model gives the keys of ``SCHEMA``. The code adds ``paper_id`` and
``title``. The verdict is ``adopt``, ``maybe`` or ``skip``; the score is a
whole number from 0 to 10. The criteria table has one row for each criterion
of ``IDEA.md``, in the same order, with a fit of 0, 1 or 2. The code also
writes ``metadata`` with ``paperworld.formats.metadata``, in the
``Metadata`` section after the title. The paper id, the verdict and the score
stay in the front matter. The parser reads only the format version
``FORMAT_VERSION``.
"""

from __future__ import annotations

from paperworld.errors import FormatError
from paperworld.formats import metadata
from paperworld.formats.markdown import (
    expect_sections,
    join_frontmatter,
    no_preamble,
    parse_bullets,
    parse_paragraph,
    parse_table,
    parse_title,
    render_bullets,
    render_table,
    split_frontmatter,
    split_sections,
)
from paperworld.formats.schema import PAPER_ID, check_schema, text, text_list

FILE_NAME: str = "EVALUATION.md"
FORMAT_VERSION: int = 1
VERDICTS: tuple[str, ...] = ("adopt", "maybe", "skip")
SECTIONS: list[str] = [
    "Metadata",
    "Verdict",
    "Criteria",
    "Strengths for this idea",
    "Risks and gaps",
    "What to take",
]
HEADERS: list[str] = ["Criterion", "Fit (0-2)", "Reason"]
SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["verdict", "score", "verdict_text", "criteria", "strengths", "risks", "take"],
    "properties": {
        "verdict": {"type": "string", "enum": list(VERDICTS)},
        "score": {"type": "integer", "minimum": 0, "maximum": 10},
        "verdict_text": text(),
        "criteria": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["id", "fit", "reason"],
                "properties": {
                    "id": {"type": "string", "pattern": r"^C\d+$"},
                    "fit": {"type": "integer", "minimum": 0, "maximum": 2},
                    "reason": text(),
                },
            },
        },
        "strengths": text_list(),
        "risks": text_list(),
        "take": text_list(),
    },
}
FULL_SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["paper_id", "title", *SCHEMA["required"]],
    "properties": {
        "paper_id": {"type": "string", "pattern": PAPER_ID},
        "title": text(300),
        **SCHEMA["properties"],
    },
}
META_KEYS: list[str] = ["paper_id", "verdict", "score"]


def merge(data: dict, paper_id: str, title: str) -> dict:
    """Add the paper id and the title to the model answer.

    Args:
        data: Model answer.
        paper_id: Id of the paper.
        title: Title of the paper.

    Returns:
        The full data in the order of ``FULL_SCHEMA``.
    """
    full = {"paper_id": paper_id, "title": title}
    for key in SCHEMA["properties"]:
        if key in data:
            full[key] = data[key]
    return full


def check(data: dict, criteria_ids: list[str] | None = None) -> list[str]:
    """Return the errors of evaluation data.

    Args:
        data: Full evaluation data, with or without ``metadata``.
        criteria_ids: Criterion ids of ``IDEA.md``, or None to skip the check.

    Returns:
        One message for each error; an empty list when the data is correct.
    """
    full = {key: value for key, value in data.items() if key != "metadata"}
    errors = check_schema(full, FULL_SCHEMA)
    if errors:
        return errors
    ids = [row["id"] for row in data["criteria"]]
    if len(set(ids)) != len(ids):
        errors.append("each criterion may have only one row")
    if criteria_ids is not None and ids != list(criteria_ids):
        errors.append(
            f"the criteria rows must be {', '.join(criteria_ids)} in this order; "
            f"found {', '.join(ids)}"
        )
    return errors


def render(data: dict) -> str:
    """Write evaluation data as ``EVALUATION.md`` text.

    Args:
        data: Full evaluation data, with ``metadata``.
    """
    rows = [[row["id"], str(row["fit"]), row["reason"]] for row in data["criteria"]]
    parts = [
        f"# Evaluation: {data['title']}",
        "## Metadata",
        metadata.render(data["metadata"]),
        "## Verdict",
        data["verdict_text"],
        "## Criteria",
        render_table(HEADERS, rows),
        "## Strengths for this idea",
        render_bullets(data["strengths"]),
        "## Risks and gaps",
        render_bullets(data["risks"]),
        "## What to take",
        render_bullets(data["take"]),
    ]
    meta = {key: data[key] for key in META_KEYS}
    return join_frontmatter(meta, "\n\n".join(parts) + "\n")


def parse(text: str) -> dict:
    """Read ``EVALUATION.md`` text into evaluation data.

    Args:
        text: ``EVALUATION.md`` text.

    Raises:
        FormatError: The text does not obey the format.
    """
    try:
        meta, body = split_frontmatter(text)
        if list(meta) != META_KEYS:
            raise ValueError(f"the front matter keys must be {META_KEYS}, in this order")
        title, rest = parse_title(body, "Evaluation: ")
        preamble, sections = split_sections(rest, 2)
        no_preamble(preamble, FILE_NAME)
        part = expect_sections(sections, SECTIONS)
        criteria = []
        for cid, fit, reason in parse_table(part["Criteria"], HEADERS, "Criteria"):
            if not fit.isdigit():
                raise ValueError(f"section 'Criteria': the fit of {cid} must be 0, 1 or 2")
            criteria.append({"id": cid, "fit": int(fit), "reason": reason})
        data = {
            "paper_id": meta["paper_id"],
            "title": title,
            "verdict": meta["verdict"],
            "score": meta["score"],
            "verdict_text": parse_paragraph(part["Verdict"], "Verdict"),
            "criteria": criteria,
            "strengths": parse_bullets(part["Strengths for this idea"], "Strengths for this idea"),
            "risks": parse_bullets(part["Risks and gaps"], "Risks and gaps"),
            "take": parse_bullets(part["What to take"], "What to take"),
            "metadata": metadata.parse(part["Metadata"], FORMAT_VERSION),
        }
    except ValueError as error:
        raise FormatError(FILE_NAME, [str(error)]) from error
    errors = check(data)
    if errors:
        raise FormatError(FILE_NAME, errors)
    return data
