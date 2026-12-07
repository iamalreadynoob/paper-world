---
name: design
description: Change a user request into hsrc sections and the matching docs/ pages, through conversation, without touching src/. Use when the user wants to plan or describe a change in hsrc first.
disable-model-invocation: true
---

# design

Change a user request into hsrc.

## Read first

- `../../syntax/README.md`, then the syntax files that it lists. These paths are relative to the folder of this skill.

## Purpose

- Talk with the user until the request is clear. Ask questions when a part of the request is not clear.
- Write the new or changed sections in hsrc.
- Use the keywords that exist when they fit.
- Change the docs pages that match the changed hsrc parts, in the same run: tutorials, how-to pages, explanation and the configuration reference. See Parallel with hsrc in `../../syntax/docs-folder.md`.
- Do not change `src/`, the docstrings included. Do not add changelog entries: `implement` adds them with the code.

## Rules

1. Do not change locked parts. See LOCK lines in `../../syntax/README.md`.
2. All hsrc output must follow the syntax.
3. Keep `docs/` parallel with hsrc. See `../../syntax/docs-folder.md`.

## Steps

Not written yet.
