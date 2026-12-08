"""The format of ``QUERIES.md``.

The data keys are ``queries``, ``dates`` and ``metadata``. A query has an
``id``, a ``text``, an ``arxiv_query`` and a list of ``criteria``. The model
gives only ``queries``. The code writes ``dates``, the date when each query
id was added, and ``metadata`` with ``paperworld.formats.metadata``. The
title is always ``Queries``. The ids are ``Q1``, ``Q2`` and so on, in order.
A new set has ``COUNT`` queries. New sets come after the old queries, so the
document can have more than ``COUNT`` queries. No query text and no arXiv
query repeats an earlier one in the document. The parser reads only the
format version ``FORMAT_VERSION``.
"""

from __future__ import annotations

from datetime import datetime

from paperworld.errors import FormatError
from paperworld.formats import metadata
from paperworld.formats.markdown import (
    expect_sections,
    no_preamble,
    parse_table,
    parse_title,
    render_table,
    split_frontmatter,
    split_list,
    split_sections,
)
from paperworld.formats.schema import check_schema, text

FILE_NAME: str = "QUERIES.md"
FORMAT_VERSION: int = 1
TITLE: str = "Queries"
COUNT: int = 10
SECTIONS: list[str] = ["Metadata", "Queries Table"]
HEADERS: list[str] = ["#", "Query", "arXiv query", "Criteria", "Date"]
DATE_FORMAT: str = "%Y-%m-%d"
SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["queries"],
    "properties": {
        "queries": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["id", "text", "arxiv_query", "criteria"],
                "properties": {
                    "id": {"type": "string", "pattern": r"^Q\d+$"},
                    "text": text(),
                    "arxiv_query": text(),
                    "criteria": {
                        "type": "array",
                        "items": {"type": "string", "pattern": r"^C\d+$"},
                    },
                },
            },
        },
    },
}


def check(
    data: dict,
    criteria_ids: list[str] | None = None,
    avoid: list[str] | None = None,
    count: int | None = None,
) -> list[str]:
    """Return the errors of query data.

    Args:
        data: Query data, with or without ``dates`` and ``metadata``.
        criteria_ids: Criterion ids of ``IDEA.md``, or None to skip the check.
        avoid: Query texts and arXiv queries of the earlier version, for ``clear``.
        count: Number of queries that the data must have, or None to skip the check.

    Returns:
        One message for each error; an empty list when the data is correct.
    """
    model_data = {key: value for key, value in data.items() if key not in ("dates", "metadata")}
    errors = check_schema(model_data, SCHEMA)
    if errors:
        return errors
    queries = data["queries"]
    if count is not None and len(queries) != count:
        errors.append(f"the document must have {count} queries; found {len(queries)}")
    ids = [query["id"] for query in queries]
    expected = [f"Q{number}" for number in range(1, len(queries) + 1)]
    if ids != expected:
        errors.append(f"query ids must be Q1 to Q{len(queries)} in order; found {', '.join(ids)}")
    seen_texts: set[str] = set()
    seen_arxiv: set[str] = set()
    avoided = {item.lower() for item in (avoid or [])}
    for query in queries:
        key = query["text"].lower()
        arxiv_key = query["arxiv_query"].lower()
        if key in seen_texts:
            errors.append(f"{query['id']}: the query text repeats an earlier query")
        if arxiv_key in seen_arxiv:
            errors.append(f"{query['id']}: the arXiv query repeats an earlier query")
        seen_texts.add(key)
        seen_arxiv.add(arxiv_key)
        if "`" in query["arxiv_query"]:
            errors.append(f"{query['id']}: the arXiv query must not contain backticks")
        if criteria_ids is not None:
            for criterion in query["criteria"]:
                if criterion not in criteria_ids:
                    errors.append(f"{query['id']}: unknown criterion {criterion}")
        if avoid is not None and (key in avoided or arxiv_key in avoided):
            errors.append(f"{query['id']}: repeats a query of the earlier version")
    if "dates" in data:
        for query in queries:
            try:
                datetime.strptime(data["dates"].get(query["id"], ""), DATE_FORMAT)
            except ValueError:
                errors.append(f"{query['id']}: the date must look like 2026-12-08")
    return errors


def render(data: dict) -> str:
    """Write query data as ``QUERIES.md`` text.

    Args:
        data: Query data, with ``dates`` and ``metadata``.
    """
    rows = [
        [
            q["id"],
            q["text"],
            f"`{q['arxiv_query']}`",
            ", ".join(q["criteria"]) or "-",
            data["dates"][q["id"]],
        ]
        for q in data["queries"]
    ]
    parts = [
        f"# {TITLE}",
        "## Metadata",
        metadata.render(data["metadata"]),
        "## Queries Table",
        render_table(HEADERS, rows),
    ]
    return "\n\n".join(parts) + "\n"


def parse(text: str) -> dict:
    """Read ``QUERIES.md`` text into query data.

    Args:
        text: ``QUERIES.md`` text.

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
        queries = []
        dates = {}
        for cid, query_text, arxiv_cell, criteria, date in parse_table(
            part["Queries Table"], HEADERS, "Queries Table"
        ):
            if len(arxiv_cell) < 3 or not (arxiv_cell.startswith("`") and arxiv_cell.endswith("`")):
                raise ValueError(f"{cid}: the arXiv query must be in backticks")
            queries.append(
                {
                    "id": cid,
                    "text": query_text,
                    "arxiv_query": arxiv_cell[1:-1],
                    "criteria": split_list(criteria),
                }
            )
            dates[cid] = date
        data = {
            "queries": queries,
            "dates": dates,
            "metadata": metadata.parse(part["Metadata"], FORMAT_VERSION),
        }
    except ValueError as error:
        raise FormatError(FILE_NAME, [str(error)]) from error
    errors = check(data)
    if errors:
        raise FormatError(FILE_NAME, errors)
    return data
