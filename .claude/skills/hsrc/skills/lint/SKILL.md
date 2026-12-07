---
name: lint
description: Fix the hsrc linter findings that need judgement, such as long sentences, passive voice, unapproved words and empty Description cells. Use when the hsrc hook reports findings that need rewording, or when the user asks to lint hsrc.
disable-model-invocation: true
---

# lint

Fix the linter findings that a script cannot fix.

## Read first

- `../../syntax/README.md`, then the syntax files that it lists. These paths are relative to the folder of this skill.
- To get all findings, run `python3 ../../scripts/lint.py <project root>`.

## Purpose

- The linter is a script, not a skill. Hooks run it automatically. The script fixes the mechanical findings: tables, header levels, missing files.
- This skill fixes the findings that need judgement: long sentences, more than one instruction in a step, passive voice, unapproved words, unclear "it" and "this", empty Description cells.
- Rewrite the text and keep its meaning. When the meaning is not clear, ask the user.
- Fix the docs findings: for `HS107` and most `HS106` findings, run `python3 ../../scripts/docs_scaffold.py <project root>`. When `docs/explanation/architecture.md` is missing, write it from the `SUMMARY.md` files.
- Do not change locked parts. Report the findings in them.

## Rules

1. Do not change locked parts. See LOCK lines in `../../syntax/README.md`.
2. All hsrc output must follow the syntax.
3. Keep `docs/` parallel with hsrc. See `../../syntax/docs-folder.md`.

## Steps

Not written yet.
