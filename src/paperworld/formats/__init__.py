"""Define, write, read and check the five strict Markdown documents."""

from __future__ import annotations

from types import ModuleType

from paperworld.errors import UsageError
from paperworld.formats import actions, evaluation, idea, queries, summary

DOCUMENTS: dict[str, ModuleType] = {
    "idea": idea,
    "queries": queries,
    "summary": summary,
    "evaluation": evaluation,
    "actions": actions,
}


def get_format(kind: str) -> ModuleType:
    """Return the format module of a document kind.

    Args:
        kind: Document kind.

    Raises:
        UsageError: The kind is not known.
    """
    try:
        return DOCUMENTS[kind]
    except KeyError:
        raise UsageError(
            f"Unknown document kind {kind!r}. Known kinds: {', '.join(DOCUMENTS)}"
        ) from None
