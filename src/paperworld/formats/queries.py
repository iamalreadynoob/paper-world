"""The format of ``QUERIES.md``.

The data keys are ``title`` and ``queries``. A query has an ``id``, a
``text``, an ``arxiv_query`` and a list of ``criteria``. The document has
exactly 10 queries, ``Q1`` to ``Q10``.
"""

from __future__ import annotations

from paperworld.errors import FormatError
from paperworld.formats.markdown import (
    parse_table,
    parse_title,
    render_table,
    split_frontmatter,
    split_list,
)
from paperworld.formats.schema import check_schema, text

FILE_NAME: str = "QUERIES.md"
COUNT: int = 10
HEADERS: list[str] = ["#", "Query", "arXiv query", "Criteria"]
SCHEMA: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["title", "queries"],
    "properties": {
        "title": text(200),
        "queries": {
            "type": "array",
            "minItems": COUNT,
            "maxItems": COUNT,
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
    data: dict, criteria_ids: list[str] | None = None, avoid: list[str] | None = None
) -> list[str]:
    """Return the errors of query data.

    Args:
        data: Query data.
        criteria_ids: Criterion ids of ``IDEA.md``, or None to skip the check.
        avoid: Query texts and arXiv queries of the earlier version, for ``clear``.

    Returns:
        One message for each error; an empty list when the data is correct.
    """
    errors = check_schema(data, SCHEMA)
    if errors:
        return errors
    queries = data["queries"]
    ids = [query["id"] for query in queries]
    expected = [f"Q{number}" for number in range(1, COUNT + 1)]
    if ids != expected:
        errors.append(f"query ids must be Q1 to Q{COUNT} in order; found {', '.join(ids)}")
    seen: set[str] = set()
    avoided = {item.lower() for item in (avoid or [])}
    for query in queries:
        key = query["text"].lower()
        if key in seen:
            errors.append(f"{query['id']}: the query text repeats an earlier query")
        seen.add(key)
        if "`" in query["arxiv_query"]:
            errors.append(f"{query['id']}: the arXiv query must not contain backticks")
        if criteria_ids is not None:
            for criterion in query["criteria"]:
                if criterion not in criteria_ids:
                    errors.append(f"{query['id']}: unknown criterion {criterion}")
        if avoid is not None and (key in avoided or query["arxiv_query"].lower() in avoided):
            errors.append(f"{query['id']}: repeats a query of the earlier version")
    return errors


def render(data: dict) -> str:
    """Write query data as ``QUERIES.md`` text.

    Args:
        data: Query data.
    """
    rows = [
        [q["id"], q["text"], f"`{q['arxiv_query']}`", ", ".join(q["criteria"]) or "-"]
        for q in data["queries"]
    ]
    return f"# Queries: {data['title']}\n\n{render_table(HEADERS, rows)}\n"


def parse(text: str) -> dict:
    """Read ``QUERIES.md`` text into query data.

    Args:
        text: ``QUERIES.md`` text.

    Raises:
        FormatError: The text does not obey the format.
    """
    try:
        _, body = split_frontmatter(text)
        title, rest = parse_title(body, "Queries: ")
        if any(line.startswith("#") for line in rest.splitlines()):
            raise ValueError("only the table may follow the title line")
        queries = []
        for cid, query_text, arxiv_cell, criteria in parse_table(rest, HEADERS, "Queries"):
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
        data = {"title": title, "queries": queries}
    except ValueError as error:
        raise FormatError(FILE_NAME, [str(error)]) from error
    errors = check(data)
    if errors:
        raise FormatError(FILE_NAME, errors)
    return data
