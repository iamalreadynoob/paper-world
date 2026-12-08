"""The shared engine that makes, edits and clears the strict documents.

- ``create`` makes a document that does not exist.
- ``edit`` sends the current document and the change request; the model
  changes only the asked parts.
- ``clear`` makes the document again from the same inputs. The model gets the
  old document once, as content that it must not repeat. Then the new
  document replaces the old one.
- ``append`` sends the current document and a request for new items. The
  model gives only the new items, which must not repeat the current items.
  The command adds them to the document.
- ``make_metadata`` gives the metadata of a document: the models, the total
  tokens, and the times of creation and of the last update.

The engine records a hash of the inputs of each document, so that
``/papers`` can show stale documents.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from paperworld import llm, prompts
from paperworld.errors import UsageError
from paperworld.formats import get_format, metadata
from paperworld.formats.markdown import flatten_text

if TYPE_CHECKING:
    from paperworld.context import Context
    from paperworld.projects import Project

TASKS: dict[str, str] = {
    "idea": "idea",
    "queries": "query",
    "summary": "extract",
    "evaluation": "evaluate",
    "actions": "actionable",
}


def parse_mode(args: list[str]) -> tuple[str, str]:
    """Read the mode and the text from command arguments.

    Args:
        args: Command arguments.

    Returns:
        The mode (``create``, ``edit`` or ``clear``) and its text.

    Raises:
        UsageError: ``edit`` has no request, or ``clear`` has extra words.

    >>> parse_mode(["edit", "add", "a", "goal"])
    ('edit', 'add a goal')
    >>> parse_mode(["clear"])
    ('clear', '')
    """
    if args and args[0] == "edit":
        instruction = " ".join(args[1:]).strip()
        if not instruction:
            raise UsageError("Give the change request after 'edit'.")
        return "edit", instruction
    if args and args[0] == "clear":
        if len(args) > 1:
            raise UsageError("'clear' takes no other words.")
        return "clear", ""
    return "create", " ".join(args).strip()


def hash_text(*parts: str) -> str:
    """Return a short hash of texts.

    Args:
        *parts: Texts.

    Returns:
        The first 16 characters of the SHA-256 hash.
    """
    return hashlib.sha256("\0".join(parts).encode("utf-8")).hexdigest()[:16]


def read_text(path: Path) -> str:
    """Return the text of a file, or an empty text.

    Args:
        path: File path.
    """
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def read_document(path: Path, kind: str) -> dict | None:
    """Read and check a document file, or return None.

    Args:
        path: Document file.
        kind: Document kind.

    Returns:
        The document data, or None when the file does not exist.

    Raises:
        FormatError: The file does not obey its format.
    """
    if not path.is_file():
        return None
    return get_format(kind).parse(path.read_text(encoding="utf-8"))


def produce(
    ctx: Context,
    kind: str,
    mode: str,
    path: Path,
    inputs: str,
    check: Callable[[dict], list[str]],
    merge: Callable[[dict], dict] | None = None,
    instruction: str | None = None,
) -> dict:
    """Get the data of a document from the model, for one mode.

    Args:
        ctx: Command context.
        kind: Document kind.
        mode: ``create``, ``edit``, ``clear`` or ``append``.
        path: Document file.
        inputs: Input text for the model.
        check: Function that returns the errors of the full data.
        merge: Function that adds the known data to the model answer.
        instruction: Change request, for ``edit``, or the request for new
            items, for ``append``.

    Returns:
        The full document data.

    Raises:
        UsageError: The document exists for ``create``, or is missing for
            ``edit``, ``clear`` and ``append``.
        FormatError: The model gave no correct answer.
    """
    fmt = get_format(kind)
    name = path.name
    current_json = None
    if mode == "create":
        if path.exists():
            raise UsageError(f"{name} exists. Use 'edit <request>' or 'clear' to change it.")
    else:
        current = read_document(path, kind)
        if current is None:
            raise UsageError(f"{name} does not exist yet. Make it first.")
        model_keys = fmt.SCHEMA["properties"]
        current_json = json.dumps(
            {key: current[key] for key in model_keys if key in current}, ensure_ascii=False
        )
    messages = prompts.build_messages(kind, mode, inputs, current_json, instruction)

    def complete(data: dict) -> dict:
        data = flatten_text(data)
        return merge(data) if merge else data

    data = llm.generate(
        ctx.llm,
        TASKS[kind],
        messages,
        fmt.FILE_NAME,
        fmt.SCHEMA,
        lambda answer: check(complete(answer)),
    )
    return complete(data)


def write_document(project: Project, kind: str, path: Path, data: dict, input_hash: str) -> None:
    """Write a document file and record its input hash.

    Args:
        project: Open project.
        kind: Document kind.
        path: Document file.
        data: Full document data.
        input_hash: Hash of the inputs.
    """
    text = get_format(kind).render(data)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".md")
    with os.fdopen(handle, "w", encoding="utf-8") as file:
        file.write(text)
    os.replace(temp, path)
    project.store.record_artifact(project.relative(path), kind, input_hash)


def make_metadata(
    ctx: Context, task: str, previous: dict | None, first_call: int, version: int
) -> dict:
    """Return the metadata of a document after a write.

    Args:
        ctx: Command context.
        task: Model task of the document.
        previous: Metadata of the old document, or None for a new document.
        first_call: Id from ``Store.last_llm_call`` before the model requests.
        version: Format version of the document.
    """
    project = ctx.require_project()
    empty: dict[str, Any] = {"models": [], "tokens": 0, "created": None}
    old = previous or empty
    models = list(old["models"])
    model = ctx.settings.model_for(task)
    if model not in models:
        models.append(model)
    now = datetime.now(UTC).strftime(metadata.TIME_FORMAT)
    return {
        "format_version": version,
        "models": models,
        "tokens": old["tokens"] + project.store.llm_tokens_since(first_call),
        "created": old["created"] or now,
        "updated": now,
    }


def artifact_state(project: Project, path: Path, input_hash: str | None) -> str:
    """Tell if a document is missing, current or stale.

    Args:
        project: Open project.
        path: Document file.
        input_hash: Hash of the current inputs, or None when an input is missing.

    Returns:
        ``-`` for a missing file, ``stale`` when the inputs changed, else ``ok``.
    """
    if not path.is_file():
        return "-"
    record = project.store.get_artifact(project.relative(path))
    if record is not None and record["input_hash"] != input_hash:
        return "stale"
    return "ok"
