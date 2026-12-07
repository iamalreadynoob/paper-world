#!/usr/bin/env python3
"""Claude Code hook entry point for the hsrc plugin.

Usage: hook.py <lock|edited|commit>   (hook input JSON on stdin)

  lock    PreToolUse on Edit/Write: show the LOCK lines of the hsrc or docs
          file, and warn before a hand edit of the script-owned API pages.
  edited  PostToolUse on Edit/Write: lint an edited hsrc file, or flag the
          mirror and the docs of an edited src file as stale.
  commit  PreToolUse on `git commit`: run the linter on the full tree and
          block the commit when there is an error.

Every mode does nothing when the project has no hsrc/ folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint  # noqa: E402


def emit(event: str, text: str) -> None:
    """Give text to Claude without blocking the tool call."""
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event,
                                             "additionalContext": text}}))


def edited_path(data: dict, root: Path) -> Path | None:
    """Return the edited file path relative to the project root, or None."""
    file_path = (data.get("tool_input") or {}).get("file_path")
    if not file_path:
        return None
    try:
        return Path(file_path).resolve().relative_to(root)
    except ValueError:
        return None


def on_lock(root: Path, rel: Path | None) -> int:
    if rel is None or rel.suffix != ".md" or rel.parts[0] not in ("hsrc", "docs"):
        return 0
    if rel.parts[:3] == ("docs", "reference", "api"):
        emit("PreToolUse",
             f"{rel} is in the API reference tree. A script writes these pages "
             "from src/: do not edit them by hand. Change the docstrings in "
             "src/, then run scripts/docs_scaffold.py.")
        return 0
    md_file = root / rel
    if not md_file.exists() or rel.parts[:2] == ("docs", "_build"):
        return 0
    prefix = lint.HSRC_LOCK if rel.parts[0] == "hsrc" else lint.DOCS_LOCK
    locks = lint.lock_lines(md_file, prefix)
    if locks:
        listed = "\n".join(f"- {text}" for text in locks)
        emit("PreToolUse",
             f"{rel} has LOCK lines. Do not change these parts, and do not "
             f"change the LOCK lines:\n{listed}")
    return 0


def on_edited(root: Path, rel: Path | None) -> int:
    if rel is None:
        return 0
    if rel.parts[0] == "hsrc" and rel.suffix == ".md":
        findings = lint.check_file(root, root / rel)
        if findings:
            listed = "\n".join(f.render(root) for f in findings)
            emit("PostToolUse",
                 f"hsrc linter findings:\n{listed}\n"
                 "Fix them. Use /hsrc:lint for findings that need rewording.")
    elif rel.parts[0] == "src" and rel.suffix == ".py":
        mirror = lint.mirror_of(root, root / rel)
        mirror_rel = mirror.relative_to(root)
        if mirror.exists():
            emit("PostToolUse",
                 f"{mirror_rel} and the docs/ pages about {rel.name} can be "
                 "stale now. Run /hsrc:sync when the code changes are complete.")
        else:
            emit("PostToolUse",
                 f"{rel} has no mirror file ({mirror_rel}). Run /hsrc:sync "
                 "when the code changes are complete.")
    return 0


def on_commit(root: Path) -> int:
    findings = lint.check_tree(root)
    for md_file in sorted((root / "hsrc").rglob("*.md")):
        findings.extend(lint.check_file(root, md_file))
    errors = [f for f in findings if f.error]
    if not errors:
        return 0
    listed = "\n".join(f.render(root) for f in errors)
    print(f"hsrc check failed. Fix these errors before the commit "
          f"(/hsrc:sync, /hsrc:lint):\n{listed}", file=sys.stderr)
    return 2  # exit code 2 blocks the tool call and shows stderr to Claude


def main(argv: list[str]) -> int:
    mode = argv[1] if len(argv) > 1 else ""
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    root = Path(data.get("cwd") or ".").resolve()
    if not (root / "hsrc").is_dir():
        return 0
    if mode == "lock":
        return on_lock(root, edited_path(data, root))
    if mode == "edited":
        return on_edited(root, edited_path(data, root))
    if mode == "commit":
        return on_commit(root)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
