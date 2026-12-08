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
# Idea: <title>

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

## QUERIES.md

```markdown
# Queries: <idea title>

| # | Query | arXiv query | Criteria |
| --- | --- | --- | --- |
| Q1 | <plain text> | `abs:"..." AND cat:cs.LG` | C1, C3 |
```

- Exactly 10 rows, `Q1` to `Q10`, with no repeated query text.
- Criteria are ids from `IDEA.md`, or `-`.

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

## EVALUATION.md

```markdown
---
paper_id: arxiv-2401.12345
verdict: adopt
score: 8
---

# Evaluation: <title>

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

## ACTIONS.md

```markdown
# Actions: <idea title>

## Synthesis

- <finding across papers> [<paper id>, <paper id>]

## Actions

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
- Sources are papers with the verdict `adopt` or `maybe`.

## Skill folder

`/skill` writes a [Claude Code skill](https://docs.claude.com/en/docs/claude-code/skills):

- `SKILL.md`: YAML front matter with `name` (lowercase words joined by `-`) and
  `description`, then the instructions.
- `references/IDEA.md` and `references/ACTIONS.md`: copies of the project files.
- `references/<paper id>.md`: the summary of each source paper, with the
  "What to take" list of its evaluation.
