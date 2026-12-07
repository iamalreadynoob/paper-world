#!/usr/bin/env python3
"""Write the mechanical parts of the docs/ folder of an hsrc project.

Usage: python3 docs_scaffold.py [project_root] [--check]

docs/ holds the traditional documentation of the project: Sphinx with MyST
Markdown, in the Diataxis sections. The rules are in ../syntax/docs-folder.md.

The script does two things:

1. It makes the starter files that are missing: docs/conf.py, docs/index.md,
   the section index pages, the changelog and the build files. It never
   changes a starter file that exists. People and skills own those files.
2. It writes the API reference tree docs/reference/api/: one page for each
   public module and package in src/. The script owns this tree. It adds,
   changes and removes the pages on each run. The text of the pages comes
   from the docstrings, through Sphinx autodoc.

--check   Change nothing. Exit with 1 when a required file is missing or the
          API reference tree is out of date.

The script does not write the pages that need judgement, such as
docs/explanation/architecture.md. The skills write them.
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    tomllib = None

# Required docs files that a skill writes, not this script.
SKILL_FILES = ("explanation/architecture.md",)
API_NOTE = ("% A script writes this page from src/ (hsrc docs_scaffold.py). "
            "Do not edit it: change the docstrings in src/.")


def project_name(root: Path) -> str:
    """Return the name in pyproject.toml, or the name of the project folder."""
    pyproject = root / "pyproject.toml"
    if tomllib and pyproject.exists():
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
            name = (data.get("project") or {}).get("name")
            if name:
                return str(name)
        except (tomllib.TOMLDecodeError, OSError):
            pass
    return root.name


CONF_PY = '''\
"""Sphinx configuration for the __PROJECT__ documentation.

hsrc wrote the first version of this file. Edit it freely: hsrc does not
change it again.
"""

import importlib.metadata
import sys
from pathlib import Path

# Import the code from src/ without an install, for autodoc.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

project = "__PROJECT__"
try:
    release = importlib.metadata.version(project)
except importlib.metadata.PackageNotFoundError:
    release = ""

extensions = [
    "myst_parser",  # Markdown pages
    "sphinx.ext.autodoc",  # API reference from docstrings
    "sphinx.ext.napoleon",  # Google-style docstrings
    "sphinx.ext.intersphinx",  # links to the Python documentation
    "sphinx.ext.viewcode",  # links to the highlighted source
    "sphinx.ext.doctest",  # run the examples in the pages: sphinx -b doctest
]

myst_enable_extensions = ["colon_fence", "deflist"]
myst_heading_anchors = 3

autodoc_member_order = "bysource"
autodoc_typehints = "description"
# Add third-party modules here when the docs build cannot import them.
autodoc_mock_imports: list[str] = []
napoleon_google_docstring = True
napoleon_numpy_docstring = False

# The doctest builder tests only the {doctest} blocks in the pages. Test the
# >>> examples in the docstrings with: python -m pytest --doctest-modules src
doctest_test_doctest_blocks = ""

intersphinx_mapping = {"python": ("https://docs.python.org/3", None)}

exclude_patterns = ["_build"]
html_theme = "furo"
html_title = project
'''

INDEX_MD = '''\
# __PROJECT__

% The introduction goes here: what the project is for, and who it is for.
% The hsrc skills keep it parallel with hsrc/SUMMARY.md.

```{toctree}
:maxdepth: 2

explanation/index
reference/index
changelog
```
'''

EXPLANATION_INDEX_MD = '''\
# Explanation

Background and design: why __PROJECT__ works the way it does.

```{toctree}
:maxdepth: 1

architecture
```
'''

REFERENCE_INDEX_MD = '''\
# Reference

Technical descriptions of the __PROJECT__ interfaces.

```{toctree}
:maxdepth: 2

api/index
```
'''

CHANGELOG_MD = '''\
# Changelog

All notable changes to this project are in this file. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
uses [Semantic Versioning](https://semver.org/).

## Unreleased
'''

REQUIREMENTS_TXT = '''\
sphinx>=7.2
myst-parser>=3.0
furo
'''

GITIGNORE = "_build/\n"


def readthedocs_yaml(root: Path) -> str:
    install = ["    - requirements: docs/requirements.txt"]
    if (root / "pyproject.toml").exists():
        install += ["    - method: pip", "      path: ."]
    return "\n".join([
        "# Read the Docs configuration. hsrc wrote the first version of this file.",
        "version: 2",
        "build:",
        "  os: ubuntu-24.04",
        "  tools:",
        '    python: "3.12"',
        "sphinx:",
        "  configuration: docs/conf.py",
        "  fail_on_warning: true",
        "python:",
        "  install:",
        *install,
        "",
    ])


def starter_files(root: Path) -> dict[str, str]:
    """Return the starter files, relative to the project root, with their text."""
    name = project_name(root)
    files = {
        "docs/conf.py": CONF_PY,
        "docs/index.md": INDEX_MD,
        "docs/explanation/index.md": EXPLANATION_INDEX_MD,
        "docs/reference/index.md": REFERENCE_INDEX_MD,
        "docs/changelog.md": CHANGELOG_MD,
        "docs/requirements.txt": REQUIREMENTS_TXT,
        "docs/.gitignore": GITIGNORE,
    }
    files = {rel: text.replace("__PROJECT__", name) for rel, text in files.items()}
    files[".readthedocs.yaml"] = readthedocs_yaml(root)
    return files


# Starter files that the linter requires (HS106). The others are optional.
REQUIRED_STARTERS = ("docs/conf.py", "docs/index.md", "docs/explanation/index.md",
                     "docs/reference/index.md", "docs/changelog.md",
                     "docs/requirements.txt")


def missing_required(root: Path) -> list[tuple[str, bool]]:
    """Return the required docs files that do not exist.

    Each item is (path relative to the project root, True when this script
    makes the file).
    """
    missing = [(rel, True) for rel in REQUIRED_STARTERS if not (root / rel).exists()]
    missing += [(f"docs/{rel}", False) for rel in SKILL_FILES
                if not (root / "docs" / rel).exists()]
    return missing


def public_modules(root: Path) -> dict[tuple[str, ...], str]:
    """Return the public modules of src/ by dotted parts.

    The kind is "module" (a .py file), "package" (a folder with __init__.py)
    or "folder" (a namespace folder with public modules below it). A name
    that starts with "_" is private, and its subtree is not in the docs.
    """
    src = root / "src"
    nodes: dict[tuple[str, ...], str] = {}
    if not src.is_dir():
        return nodes
    for py_file in sorted(src.rglob("*.py")):
        parts = py_file.relative_to(src).with_suffix("").parts
        kind = "module"
        if parts[-1] == "__init__":
            parts, kind = parts[:-1], "package"
        if not parts or any(p.startswith("_") or not p.isidentifier() for p in parts):
            continue
        for i in range(1, len(parts)):
            if nodes.get(parts[:i]) != "package":
                nodes[parts[:i]] = "folder"
        if kind == "package" or parts not in nodes:
            nodes[parts] = kind
    return nodes


def api_pages(root: Path) -> dict[Path, str]:
    """Return the pages of docs/reference/api/ that src/ needs, with their text."""
    api = root / "docs" / "reference" / "api"
    nodes = public_modules(root)

    def page_of(parts: tuple[str, ...]) -> Path:
        if nodes[parts] == "module":
            return api.joinpath(*parts[:-1], parts[-1] + ".md")
        return api.joinpath(*parts, "index.md")

    def toctree(parent: tuple[str, ...]) -> list[str]:
        entries = [c[-1] if nodes[c] == "module" else f"{c[-1]}/index"
                   for c in nodes if len(c) == len(parent) + 1 and c[:-1] == parent]
        if not entries:
            return []
        return ["```{toctree}", ":maxdepth: 1", "", *sorted(entries), "```", ""]

    pages: dict[Path, str] = {}
    root_lines = ["# API reference", "", API_NOTE, "",
                  "These pages come from the docstrings in `src/`.", ""]
    root_lines += toctree(()) or ["No public modules yet.", ""]
    pages[api / "index.md"] = "\n".join(root_lines).rstrip() + "\n"

    for parts, kind in nodes.items():
        dotted = ".".join(parts)
        lines = [f"# `{dotted}`", "", API_NOTE, ""]
        if kind in ("module", "package"):
            lines += ["```{eval-rst}", f".. automodule:: {dotted}",
                      "   :members:", "   :show-inheritance:", "```", ""]
        lines += toctree(parts)
        pages[page_of(parts)] = "\n".join(lines).rstrip() + "\n"
    return pages


def api_is_current(root: Path) -> bool:
    api = root / "docs" / "reference" / "api"
    want = api_pages(root)
    have = set(api.rglob("*.md")) if api.is_dir() else set()
    if have != set(want):
        return False
    return all(path.read_text(encoding="utf-8") == text for path, text in want.items())


def write_api(root: Path) -> list[str]:
    """Bring docs/reference/api/ up to date. Return one line for each change."""
    api = root / "docs" / "reference" / "api"
    want = api_pages(root)
    changes: list[str] = []
    for path, text in want.items():
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            changes.append(f"wrote {path.relative_to(root)}")
    if api.is_dir():
        for md_file in sorted(api.rglob("*.md")):
            if md_file not in want:
                md_file.unlink()
                changes.append(f"removed {md_file.relative_to(root)}")
        for folder in sorted((p for p in api.rglob("*") if p.is_dir()), reverse=True):
            if not any(folder.iterdir()):
                folder.rmdir()
    return changes


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    check = "--check" in argv
    root = Path(args[0] if args else ".").resolve()
    if not (root / "hsrc").is_dir():
        print(f"{root} has no hsrc/ folder", file=sys.stderr)
        return 1

    if check:
        problems = [f"{rel}: missing" for rel, _ in missing_required(root)]
        if not api_is_current(root):
            problems.append("docs/reference/api/: missing or out of date")
        for problem in problems:
            print(problem)
        return 1 if problems else 0

    for rel, text in starter_files(root).items():
        path = root / rel
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(f"made {rel}")
    for change in write_api(root):
        print(change)
    for rel, made_by_script in missing_required(root):
        if not made_by_script:
            print(f"{rel} is missing. A skill writes it from the hsrc SUMMARY.md files.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
