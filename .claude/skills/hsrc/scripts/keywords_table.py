#!/usr/bin/env python3
"""Write the pseudo keyword tables at the top of hsrc/KEYWORDS.md.

Usage: python3 keywords_table.py [project_root] [--check]

The tables come from ../syntax/pseudo-keywords.md, so a developer sees every
standard keyword and its meaning in the project itself. The script puts them
between two marker comments, after the # header and the LOCK lines, and
replaces them on each run. A row says "Overridden below." when the root
KEYWORDS.md defines a keyword with the same name.

--check   Change nothing. Exit with 1 when the tables are missing or out of date.

The script does not edit a file that has LOCK lines (see the LOCK rules in
../syntax/README.md). It reports the change and exits with 1.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint  # noqa: E402

PLUGIN = Path(__file__).resolve().parent.parent
PSEUDO = PLUGIN / "syntax" / "pseudo-keywords.md"
START = "<!-- hsrc:pseudo-keywords start"
END = "<!-- hsrc:pseudo-keywords end -->"
KEYWORD_HEADER = re.compile(r"^## ([A-Z][A-Z0-9_]*)(\(.*\))?\s*$")


def plugin_version() -> str:
    manifest = PLUGIN / ".claude-plugin" / "plugin.json"
    return json.loads(manifest.read_text(encoding="utf-8"))["version"]


def parse_pseudo() -> tuple[list[dict], list[str]]:
    """Return the action keywords and the rows of the source keyword table."""
    actions: list[dict] = []
    source_rows: list[str] = []
    current: dict | None = None
    section = None
    in_source = False
    for line in PSEUDO.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_source = line.strip() == "## Source keywords"
            match = KEYWORD_HEADER.match(line)
            current = None
            if match and not in_source:
                current = {"name": match[1], "params": match[2] or "",
                           "wraps": False, "meaning": ""}
                actions.append(current)
            section = None
            continue
        if in_source:
            if line.startswith("|"):
                source_rows.append(line)
            continue
        if current is None:
            continue
        if line.startswith("### "):
            section = line[4:].strip()
        elif section == "Description" and not current["meaning"] \
                and line.strip() and not line.startswith("-"):
            current["meaning"] = line.strip()
        elif section == "Instructions" and "Run the nested steps." in line:
            current["wraps"] = True
    return actions, source_rows


def build_block(overridden: set[str]) -> list[str]:
    actions, source_rows = parse_pseudo()
    block = [
        f"{START} · plugin {plugin_version()} -->",
        "",
        "**Pseudo keywords.** Every hsrc file can use these keywords. They come "
        "from the hsrc plugin. A script writes this part: do not edit it. To "
        "change a keyword for this project, define it again below.",
        "",
        "| Keyword | Wraps | Meaning |",
        "| --- | --- | --- |",
    ]
    for kw in actions:
        name = f"@{kw['name']}{kw['params']}".replace("|", "\\|")
        meaning = kw["meaning"]
        if kw["name"] in overridden:
            meaning += " Overridden below."
        block.append(f"| {name} | {'yes' if kw['wraps'] else ''} | {meaning} |")
    block += [
        "",
        "**Source keywords.** Use these only in the `Value` column of an "
        "Arguments table.",
        "",
        *source_rows,
        "",
        END,
    ]
    return block


def strip_block(lines: list[str]) -> list[str]:
    out, inside = [], False
    for line in lines:
        if line.startswith(START):
            inside = True
        elif inside:
            inside = line.strip() != END
        else:
            out.append(line)
    return out


def render(text: str) -> str:
    lines = strip_block(text.splitlines())
    if not any(line.startswith("# ") for line in lines):
        lines = ["# Keywords", ""] + lines
    overridden = {m[1] for line in lines if (m := KEYWORD_HEADER.match(line))}

    # Insert after the # header and the LOCK lines that follow it.
    at = next(i for i, line in enumerate(lines) if line.startswith("# ")) + 1
    scan = at
    while scan < len(lines) and (not lines[scan].strip()
                                 or lines[scan].startswith("- LOCK:")):
        if lines[scan].startswith("- LOCK:"):
            at = scan + 1
        scan += 1
    rest = lines[at:]
    while rest and not rest[0].strip():
        rest.pop(0)
    new = lines[:at] + [""] + build_block(overridden) + ([""] + rest if rest else [])
    return "\n".join(new) + "\n"


def is_current(root: Path) -> bool:
    path = root / "hsrc" / "KEYWORDS.md"
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    return render(text) == text


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    check = "--check" in argv
    root = Path(args[0] if args else ".").resolve()
    if not (root / "hsrc").is_dir():
        print(f"{root} has no hsrc/ folder", file=sys.stderr)
        return 1
    path = root / "hsrc" / "KEYWORDS.md"
    rel = path.relative_to(root)
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    new = render(old)
    if path.exists() and new == old:
        return 0
    if check:
        print(f"{rel}: the pseudo keyword tables are missing or out of date")
        return 1
    if path.exists() and lint.lock_lines(path):
        print(f"{rel} has LOCK lines, so the script does not edit it. "
              "An agent must update the pseudo keyword tables.")
        return 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(new, encoding="utf-8")
    print(f"updated {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
