---
name: generalize
description: Find step patterns that repeat in hsrc Instructions and replace them with keywords at the right folder level. Use when the user asks to find keywords or reduce repetition in hsrc.
disable-model-invocation: true
---

# generalize

Find patterns that repeat in hsrc, and replace them with keywords.

## Read first

- `../../syntax/README.md`, then the syntax files that it lists. These paths are relative to the folder of this skill.

## Purpose

- Find sequences of steps that repeat in the Instructions.
- Find steps that an existing keyword covers already.
- Propose a keyword for each new pattern, in the `KEYWORDS.md` of the lowest folder that holds all uses of the pattern.
- Replace the repeated steps with the keyword.
- Do not change `docs/`. The docs do not use keywords, and a keyword does not change the meaning of the steps.

## Rules

1. Do not change locked parts. See LOCK lines in `../../syntax/README.md`.
2. All hsrc output must follow the syntax.

## Steps

Not written yet.
