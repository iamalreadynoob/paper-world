"""The format of ``SUMMARY.md``.

The model gives the keys of ``SCHEMA``. The code adds the paper metadata:
``paper_id``, ``authors``, ``year`` and ``source``. A key result has a
``claim`` and a ``value``. A technique has a ``name``, a ``how`` and a
``when``. The TL;DR has 3 sentences or fewer. The summary does not use the
idea, so one summary is correct for all ideas. The code also writes
``metadata`` with ``paperworld.formats.metadata``, in the ``Metadata``
section after the title. The paper data stays in the front matter. The
parser reads only the format version ``FORMAT_VERSION``.
"""

from __future__ import annotations

import re

from paperworld.errors import FormatError
from paperworld.formats import metadata
from paperworld.formats.markdown import (
    expect_sections,
    join_frontmatter,
    match_line,
    no_preamble,
    parse_bullets,
    parse_paragraph,
    parse_title,
    render_bullets,
    split_frontmatter,
    split_sections,
)
from paperworld.formats.schema import PAPER_ID, check_schema, text, text_list

FILE_NAME: str = "SUMMARY.md"
FORMAT_VERSION: int = 1
SECTIONS: list[str] = [
    "Metadata",
    "TL;DR",
    "Problem",
    "Method",
    "Key results",
    "Limitations",
    "Reusable techniques",
]
SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["title", "tldr", "problem", "method", "key_results", "limitations", "techniques"],
    "properties": {
        "title": text(300),
        "tldr": text(),
        "problem": text(),
        "method": text(),
        "key_results": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["claim", "value"],
                "properties": {"claim": text(), "value": text()},
            },
        },
        "limitations": text_list(),
        "techniques": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["name", "how", "when"],
                "properties": {"name": text(), "how": text(), "when": text()},
            },
        },
    },
}
META_KEYS: list[str] = ["paper_id", "title", "authors", "year", "source"]
FULL_SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": META_KEYS + [key for key in SCHEMA["required"] if key != "title"],
    "properties": {
        "paper_id": {"type": "string", "pattern": PAPER_ID},
        "title": text(300),
        "authors": {"type": "array", "items": {"type": "string"}},
        "year": {"type": ["integer", "null"]},
        "source": {"type": "string"},
        **{key: value for key, value in SCHEMA["properties"].items() if key != "title"},
    },
}
MAX_SENTENCES: int = 3
WHEN_SEP: str = "; when to use: "
TECHNIQUE_LINE: re.Pattern[str] = re.compile(r"\*\*(.+?)\*\*: (.+?); when to use: (.+)")


def merge(data: dict, paper: dict) -> dict:
    """Add the paper metadata to the model answer.

    Args:
        data: Model answer.
        paper: Paper from the store.

    Returns:
        The full data in the order of ``FULL_SCHEMA``.
    """
    full = {
        "paper_id": paper["id"],
        "title": paper.get("title") or data.get("title", ""),
        "authors": list(paper.get("authors") or []),
        "year": paper.get("year"),
        "source": paper.get("source_url") or paper.get("ref", ""),
    }
    for key in FULL_SCHEMA["properties"]:
        if key not in full and key in data:
            full[key] = data[key]
    return full


def check(data: dict) -> list[str]:
    """Return the errors of summary data.

    Args:
        data: Full summary data, with or without ``metadata``.

    Returns:
        One message for each error; an empty list when the data is correct.
    """
    full = {key: value for key, value in data.items() if key != "metadata"}
    errors = check_schema(full, FULL_SCHEMA)
    if errors:
        return errors
    sentences = re.findall(r"[.!?](?=\s|$)", data["tldr"])
    if len(sentences) > MAX_SENTENCES:
        errors.append(f"tldr has {len(sentences)} sentences; the limit is {MAX_SENTENCES}")
    for index, result in enumerate(data["key_results"]):
        if ": " in result["claim"]:
            errors.append(f"key_results[{index}]: the claim must not contain ': '")
    for index, technique in enumerate(data["techniques"]):
        if "**" in technique["name"]:
            errors.append(f"techniques[{index}]: the name must not contain '**'")
        if WHEN_SEP in technique["how"]:
            errors.append(f"techniques[{index}]: 'how' must not contain {WHEN_SEP.strip()!r}")
    return errors


def render(data: dict) -> str:
    """Write summary data as ``SUMMARY.md`` text.

    Args:
        data: Full summary data, with ``metadata``.
    """
    parts = [
        f"# {data['title']}",
        "## Metadata",
        metadata.render(data["metadata"]),
        "## TL;DR",
        data["tldr"],
        "## Problem",
        data["problem"],
        "## Method",
        data["method"],
        "## Key results",
        render_bullets([f"{r['claim']}: {r['value']}" for r in data["key_results"]]),
        "## Limitations",
        render_bullets(data["limitations"]),
        "## Reusable techniques",
        render_bullets(
            [f"**{t['name']}**: {t['how']}{WHEN_SEP}{t['when']}" for t in data["techniques"]]
        ),
    ]
    meta = {key: data[key] for key in META_KEYS}
    return join_frontmatter(meta, "\n\n".join(parts) + "\n")


def parse(text: str) -> dict:
    """Read ``SUMMARY.md`` text into summary data.

    Args:
        text: ``SUMMARY.md`` text.

    Raises:
        FormatError: The text does not obey the format.
    """
    try:
        meta, body = split_frontmatter(text)
        if list(meta) != META_KEYS:
            raise ValueError(f"the front matter keys must be {META_KEYS}, in this order")
        title, rest = parse_title(body, "")
        if title != str(meta["title"]).strip():
            raise ValueError("the title line must be equal to the front matter title")
        preamble, sections = split_sections(rest, 2)
        no_preamble(preamble, FILE_NAME)
        part = expect_sections(sections, SECTIONS)
        results = []
        for item in parse_bullets(part["Key results"], "Key results"):
            if ": " not in item:
                raise ValueError(f"section 'Key results': {item!r} must have the form claim: value")
            claim, value = item.split(": ", 1)
            results.append({"claim": claim, "value": value})
        techniques = []
        for item in parse_bullets(part["Reusable techniques"], "Reusable techniques"):
            name, how, when = match_line(
                TECHNIQUE_LINE,
                item,
                "Reusable techniques",
                "**name**: how; when to use: when",
            )
            techniques.append({"name": name, "how": how, "when": when})
        data = {
            "paper_id": meta["paper_id"],
            "title": title,
            "authors": meta["authors"] if meta["authors"] is not None else [],
            "year": meta["year"],
            "source": "" if meta["source"] is None else meta["source"],
            "tldr": parse_paragraph(part["TL;DR"], "TL;DR"),
            "problem": parse_paragraph(part["Problem"], "Problem"),
            "method": parse_paragraph(part["Method"], "Method"),
            "key_results": results,
            "limitations": parse_bullets(part["Limitations"], "Limitations"),
            "techniques": techniques,
            "metadata": metadata.parse(part["Metadata"], FORMAT_VERSION),
        }
    except ValueError as error:
        raise FormatError(FILE_NAME, [str(error)]) from error
    errors = check(data)
    if errors:
        raise FormatError(FILE_NAME, errors)
    return data
