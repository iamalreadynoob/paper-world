# File formats

paperworld writes five documents with a strict format. It reads them back
with the same rules, also after you edit them by hand. A file that breaks a
rule gives an error that lists every problem, and the command stops.

General rules:

- Headers, their order and the bullet labels are fixed.
- Each paragraph and each bullet is one line.
- An empty list is the single bullet `- None.`.
- Paper ids start with their kind: `arxiv-2401.12345`, `doi-10.1000-xyz`,
  `url-example.org-paper`, `pdf-my-paper`.

## Project folder

```
<projects_dir>/<name>/
  .paperworld/state.db     settings, papers, candidates, file records
  IDEA.md
  QUERIES.md
  ACTIONS.md
  papers/<paper id>/
    paper.pdf
    SUMMARY.md
    EVALUATION.md
  skills/<skill name>/
    SKILL.md
    references/
```

## IDEA.md

```markdown
# <title>

## Metadata

- **Format version**: 1
- **Models**: <model>, <model>
- **Tokens**: 12,345
- **Created**: 2026-12-08 14:02 UTC
- **Updated**: 2026-12-08 15:40 UTC

## Problem

<paragraph>

## Goal

<paragraph>

## Scope

### In scope

- <item>

### Out of scope

- <item>

## Constraints

- <item>

## Key concepts

- **<term>**: <definition>

## Open questions

- <item>

## Evaluation criteria

- **C1** <name>: <what a useful paper shows>
```

- 3 to 7 criteria, numbered `C1`, `C2` and so on. A criterion name has no `:`.
- At least one in-scope item, one out-of-scope item and one key concept.
- paperworld writes the `Metadata` section, not the model:
  - **Format version**: the version of the `IDEA.md` format. paperworld reads
    only version 1.
  - **Models**: all models that wrote or changed the file.
  - **Tokens**: the total tokens of all model requests for the file, the
    corrections included.
  - **Created** and **Updated**: UTC times. `/idea clear` keeps the time of
    creation.

## QUERIES.md

```markdown
# Queries

## Metadata

- **Format version**: 1
- **Models**: <model>, <model>
- **Tokens**: 12,345
- **Created**: 2026-12-08 14:02 UTC
- **Updated**: 2026-12-08 15:40 UTC

## Queries Table

| # | Query | arXiv query | Criteria | Date |
| --- | --- | --- | --- | --- |
| Q1 | <plain text> | `abs:"..." AND cat:cs.LG` | C1, C3 | 2026-12-08 |
```

- The title is always `Queries`.
- Each new set has 10 queries. `/query` adds a new set after the old queries,
  so the ids go on: `Q11` to `Q20`, then `Q21` to `Q30`, and so on.
- The ids are `Q1`, `Q2` and so on, in order. No query text and no arXiv
  query repeats an earlier one.
- Criteria are ids from `IDEA.md`, or `-`.
- **Date** is the day when the query was added, in UTC. `/query edit` keeps
  the dates.
- The `Metadata` section follows the same rules as in `IDEA.md`. paperworld
  reads only format version 1 of `QUERIES.md`.

## SUMMARY.md

```markdown
---
paper_id: arxiv-2401.12345
title: <title>
authors:
- <name>
year: 2024
source: https://arxiv.org/abs/2401.12345
---

# <title>

## Metadata

- **Format version**: 1
- **Models**: <model>, <model>
- **Tokens**: 12,345
- **Created**: 2026-12-08 14:02 UTC
- **Updated**: 2026-12-08 15:40 UTC

## TL;DR

<3 sentences or fewer>

## Problem

<paragraph>

## Method

<paragraph>

## Key results

- <claim>: <number or metric>

## Limitations

- <item>

## Reusable techniques

- **<name>**: <how it works>; when to use: <when>
```

- The summary does not depend on the idea.
- The front matter comes from the paper metadata. The title line equals the
  front matter title.
- The `Metadata` section follows the same rules as in `IDEA.md`. paperworld
  reads only format version 1 of `SUMMARY.md`.

## EVALUATION.md

```markdown
---
paper_id: arxiv-2401.12345
verdict: adopt
score: 8
---

# Evaluation: <title>

## Metadata

- **Format version**: 1
- **Models**: <model>, <model>
- **Tokens**: 12,345
- **Created**: 2026-12-08 14:02 UTC
- **Updated**: 2026-12-08 15:40 UTC

## Verdict

<paragraph>

## Criteria

| Criterion | Fit (0-2) | Reason |
| --- | --- | --- |
| C1 | 2 | <reason> |

## Strengths for this idea

- <item>

## Risks and gaps

- <item>

## What to take

- <item>
```

- `verdict` is `adopt`, `maybe` or `skip`. `score` is 0 to 10.
- One criteria row for each criterion of `IDEA.md`, in the same order.
- The `Metadata` section follows the same rules as in `IDEA.md`. paperworld
  reads only format version 1 of `EVALUATION.md`.

## ACTIONS.md

```markdown
# Actions

## Metadata

- **Format version**: 1
- **Models**: <model>, <model>
- **Tokens**: 12,345
- **Created**: 2026-12-08 14:02 UTC
- **Updated**: 2026-12-08 15:40 UTC

## Synthesis

- <finding across papers> [<paper id>, <paper id>]

## Action Space

### A1: <imperative title>

- Priority: high
- Effort: S
- Criteria: C1, C3
- Sources: <paper id>, <paper id>
- Why: <text>
- How: <text>
- Comment: <text>

## Conflicts

- <item>

## Not used

- <paper id>: <reason>
```

- 1 to 10 synthesis items, each with at least one source.
- `Priority` is `high`, `medium` or `low`. `Effort` is `S`, `M` or `L`.
- Sources are papers with the verdict `adopt` or `maybe`, and with a score of
  `actionable.min_score` or more when that setting has a value.
- The title is always `Actions`. The actions are in the `Action Space` section.
- The `Metadata` section follows the same rules as in `IDEA.md`. paperworld
  reads only format version 1 of `ACTIONS.md`.

## Skill folder

`/skill` writes a [Claude Code skill](https://docs.claude.com/en/docs/claude-code/skills):

- `SKILL.md`: YAML front matter with `name` (lowercase words joined by `-`) and
  `description`, then the instructions.
- `references/IDEA.md` and `references/ACTIONS.md`: copies of the project files.
- `references/<paper id>.md`: the summary of each source paper, with the
  "What to take" list of its evaluation.
