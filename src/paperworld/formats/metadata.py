"""The ``Metadata`` section that the documents put after their title.

The metadata keys are ``format_version``, ``models``, ``tokens``, ``created``
and ``updated``. The code writes the metadata, not the model. Each format
gives its own format version. The parser reads only that version.
"""

from __future__ import annotations

import re
from datetime import datetime

from paperworld.formats.markdown import match_line, parse_bullets, render_bullets

SECTION: str = "Metadata"
TIME_FORMAT: str = "%Y-%m-%d %H:%M UTC"
FIELDS: dict[str, str] = {
    "format_version": "Format version",
    "models": "Models",
    "tokens": "Tokens",
    "created": "Created",
    "updated": "Updated",
}
LINE: re.Pattern[str] = re.compile(r"\*\*(.+?)\*\*: (.+)")


def render(metadata: dict) -> str:
    """Write the metadata as a bullet list.

    Args:
        metadata: Metadata with the keys of ``FIELDS``.
    """
    values = {
        "format_version": str(metadata["format_version"]),
        "models": ", ".join(metadata["models"]),
        "tokens": f"{metadata['tokens']:,}",
        "created": metadata["created"],
        "updated": metadata["updated"],
    }
    return render_bullets([f"**{label}**: {values[key]}" for key, label in FIELDS.items()])


def parse(body: str, version: int) -> dict:
    """Read the bullet list of the ``Metadata`` section.

    Args:
        body: Text of the ``Metadata`` section.
        version: Format version that the document must have.

    Raises:
        ValueError: The section does not obey the format.
    """
    fields = [
        match_line(LINE, item, SECTION, "**label**: value") for item in parse_bullets(body, SECTION)
    ]
    labels = [label for label, _ in fields]
    expected = list(FIELDS.values())
    if labels != expected:
        raise ValueError(f"section 'Metadata' must have the fields {', '.join(expected)} in order")
    values = dict(zip(FIELDS, (value.strip() for _, value in fields), strict=True))
    if values["format_version"] != str(version):
        raise ValueError(
            f"format version {values['format_version']} is not supported; "
            f"paperworld reads version {version}"
        )
    models = [model.strip() for model in values["models"].split(",")]
    if not all(models):
        raise ValueError("Metadata: each model must have a name")
    tokens = values["tokens"].replace(",", "")
    if not tokens.isdigit():
        raise ValueError("Metadata: the tokens must be a number")
    for key in ("created", "updated"):
        try:
            datetime.strptime(values[key], TIME_FORMAT)
        except ValueError:
            raise ValueError(
                f"Metadata: {FIELDS[key]} must look like 2026-12-08 14:02 UTC"
            ) from None
    return {
        "format_version": version,
        "models": models,
        "tokens": int(tokens),
        "created": values["created"],
        "updated": values["updated"],
    }
