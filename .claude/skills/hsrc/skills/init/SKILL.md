---
name: init
description: Set up the hsrc structure in a repository for the first time, as a mirror of src/, and the docs/ folder that goes parallel with it. Use when the user asks to start hsrc in a new or existing Python project.
disable-model-invocation: true
---

# init

Set up hsrc and `docs/` in a repository for the first time.

## Read first

- `../../syntax/README.md`, then the syntax files that it lists. These paths are relative to the folder of this skill.

## Purpose

- Make `hsrc/` as a mirror of `src/`: one `.md` file for each `.py` file, and one `SUMMARY.md` and one `KEYWORDS.md` in each folder.
- Make an empty `hsrc/KNOWN_ISSUES.md`.
- Write the pseudo keyword tables at the top of `hsrc/KEYWORDS.md`: run `python3 ../../scripts/keywords_table.py <project root>`.
- Fill the parts that come from the code: headers, names, types, scopes and default values.
- Write the first drafts of the human parts: summaries, Description cells and Instructions.
- Make `docs/`: run `python3 ../../scripts/docs_scaffold.py <project root>`. The script makes the starter files and the API reference pages.
- Write the first drafts of the docs pages that come from hsrc: the introduction in `docs/index.md`, and `docs/explanation/architecture.md` from the `SUMMARY.md` files.
- When the code has a clear entry point for users, such as a CLI or a public API, write a first tutorial.
- Report the public names in `src/` that have no docstring. Add the docstrings from the hsrc drafts only when the user agrees. Do not change other code.
- When `docs/` exists already, keep its pages. When it uses a different tool, such as MkDocs, ask the user before you change it.
- Work on a new repository with no code, and on a repository with existing code.

## Rules

1. Do not change locked parts. See LOCK lines in `../../syntax/README.md`.
2. All hsrc output must follow the syntax.
3. Keep `docs/` parallel with hsrc. See `../../syntax/docs-folder.md`.

## Steps

Not written yet.
