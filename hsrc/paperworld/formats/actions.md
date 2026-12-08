# `actions.py`

The format of `ACTIONS.md`.

- The data keys are `synthesis`, `actions`, `conflicts`, `not_used` and `metadata`.
- The model gives the keys of `SCHEMA`. The code writes `metadata` with `paperworld.formats.metadata`.
- The title is always `Actions`. The actions are in the `Action Space` section.
- The parser reads only the format version `FORMAT_VERSION`.
- A synthesis item has a `text` and a list of `sources`.
- An action has an `id`, a `title`, a `priority`, an `effort`, lists of `criteria` and `sources`, a `why`, a `how` and a `comment`.
- A not-used item has a `paper_id` and a `reason`.

```markdown
# Actions

## Metadata

- **Format version**: 1
- **Models**: <model>, <model>
- **Tokens**: 12,345
- **Created**: 2026-12-08 14:02 UTC
- **Updated**: 2026-12-08 15:40 UTC

## Synthesis

- <finding> [<paper id>, <paper id>]

## Action Space

### A1: <title>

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

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `FILE_NAME` | str | File name of the document | `"ACTIONS.md"` |
| `FORMAT_VERSION` | int | Version of the format that this module writes and reads | `1` |
| `TITLE` | str | Title of the document | `"Actions"` |
| `SECTIONS` | list[str] | `##` sections, in order | `["Metadata", "Synthesis", "Action Space", "Conflicts", "Not used"]` |
| `FIELDS` | list[tuple[str, str]] | Bullet labels of an action and their data keys, in order | `Priority`, `Effort`, `Criteria`, `Sources`, `Why`, `How`, `Comment` |
| `PRIORITIES` | tuple[str, ...] | Possible priorities | `("high", "medium", "low")` |
| `EFFORTS` | tuple[str, ...] | Possible efforts | `("S", "M", "L")` |
| `MAX_SYNTHESIS` | int | Largest number of synthesis items | `10` |
| `_IDS` | dict | JSON schema of a list of 1 or more paper ids | - |
| `SCHEMA` | dict | JSON schema of the model answer: `synthesis`, `actions`, `conflicts`, `not_used` | - |
| `SYNTHESIS_LINE` | re.Pattern | Pattern of a synthesis bullet | `^(.+) \[([^\[\]]+)\]$` |
| `ACTION_HEADER` | re.Pattern | Pattern of an action header | `^(A\d+): (.+)$` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `check` | public | list[str] | Return the errors of action data |
| `render` | public | str | Write action data as `ACTIONS.md` text |
| `parse` | public | dict | Read `ACTIONS.md` text into action data |

### `check`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Action data, with or without `metadata` | - |
| `criteria_ids` | list[str] \| None | Criterion ids of `IDEA.md`, or None to skip the check | `None` |
| `source_ids` | list[str] \| None | Ids of the source papers, or None to skip the check | `None` |
| `known_ids` | list[str] \| None | Ids of all evaluated papers, or None to skip the check | `None` |

#### Instructions

1. Get the errors from `check_schema` with `SCHEMA`, for the data without `metadata`. If there are errors, return them.
2. Add an error when the action ids are not `A1`, `A2` and so on, in order.
3. Add an error for each synthesis text that ends with `]`, because `SYNTHESIS_LINE` cannot read it back.
4. If `criteria_ids` is not None, add an error for each action criterion that is not in `criteria_ids`.
5. If `source_ids` is not None, add an error for each synthesis source and action source that is not in `source_ids`: the id is not a source paper.
6. If `known_ids` is not None, add an error for each not-used paper id that is not in `known_ids`.
7. Return the errors.

### `render`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Action data, with `metadata` | - |

#### Instructions

1. Write the document with the template above. Write the `Metadata` section with `paperworld.formats.metadata.render`. Write an empty criteria list as `-`.
2. Return the text.

### `parse`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | `ACTIONS.md` text | - |

#### Instructions

1. @STRICT_PARSE(`text`, `FILE_NAME`):
   1. Read the title with `parse_title` and no prefix. @GUARD(the title is `TITLE`, `ValueError`).
   2. Read the sections with `expect_sections` and `SECTIONS`.
   3. Read `Metadata` with `paperworld.formats.metadata.parse` and `FORMAT_VERSION`.
   4. Read each `Synthesis` bullet with `SYNTHESIS_LINE`, and its sources with `split_list`.
   5. Split `Action Space` at the `###` headers. Read each header with `ACTION_HEADER`.
   6. Read the bullets of each action. The labels must be equal to the labels of `FIELDS`, in order.
   7. Read `Conflicts` as a bullet list, and each `Not used` bullet as `paper id: reason`.
