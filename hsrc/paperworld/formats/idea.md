# `idea.py`

The format of `IDEA.md`.

- The data keys are `title`, `metadata`, `problem`, `goal`, `in_scope`, `out_of_scope`, `constraints`, `key_concepts`, `open_questions` and `criteria`.
- The model gives all keys except `metadata`. The code writes `metadata` with `paperworld.formats.metadata`.
- A key concept has a `term` and a `definition`. A criterion has an `id`, a `name` and a `description`.
- The criteria tell what a useful paper shows. The other documents refer to the criteria by id.
- The parser reads only the format version `FORMAT_VERSION`.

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

- **C1** <name>: <description>
```

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `FILE_NAME` | str | File name of the document | `"IDEA.md"` |
| `FORMAT_VERSION` | int | Version of the format that this module writes and reads | `1` |
| `SECTIONS` | list[str] | `##` sections, in order | `["Metadata", "Problem", "Goal", "Scope", "Constraints", "Key concepts", "Open questions", "Evaluation criteria"]` |
| `SCHEMA` | dict | JSON schema of the data from the model, without `metadata`; 1 or more scope items and key concepts, 3 to 7 criteria | - |
| `CONCEPT_LINE` | re.Pattern | Pattern of a key concept bullet | `^\*\*(.+?)\*\*: (.+)$` |
| `CRITERION_LINE` | re.Pattern | Pattern of a criterion bullet | `^\*\*(C\d+)\*\* ([^:]+): (.+)$` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `criteria_ids` | public | list[str] | Return the ids of the criteria |
| `check` | public | list[str] | Return the errors of idea data |
| `render` | public | str | Write idea data as `IDEA.md` text |
| `parse` | public | dict | Read `IDEA.md` text into idea data |

### `criteria_ids`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Idea data | - |

#### Instructions

1. Return the `id` of each criterion, in order.

### `check`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Idea data, with or without `metadata` | - |

#### Instructions

1. Get the errors from `paperworld.formats.schema.check_schema` with `SCHEMA`, for the data without `metadata`. If there are errors, return them.
2. Add an error when the criterion ids are not `C1`, `C2` and so on, in order.
3. Add an error for each criterion name that has `:`.
4. Add an error for each key concept term that has `**`.
5. Return the errors.

### `render`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Idea data, with `metadata` | - |

#### Instructions

1. Write the document with the template above. Write the `Metadata` section with `paperworld.formats.metadata.render`. Write each other list with `paperworld.formats.markdown.render_bullets`.
2. Return the text.

### `parse`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | `IDEA.md` text | - |

#### Instructions

1. @STRICT_PARSE(`text`, `FILE_NAME`):
   1. Read the title with `parse_title` and no prefix.
   2. Read the `##` sections with `split_sections` and `expect_sections` with `SECTIONS`. Check that no text comes before them with `no_preamble`.
   3. Read `Metadata` with `paperworld.formats.metadata.parse` and `FORMAT_VERSION`.
   4. Read `Problem` and `Goal` as paragraphs.
   5. Read the `###` sections `In scope` and `Out of scope` of `Scope` as bullet lists, also with `no_preamble`.
   6. Read `Constraints` and `Open questions` as bullet lists.
   7. Read each bullet of `Key concepts` with `CONCEPT_LINE`, and each bullet of `Evaluation criteria` with `CRITERION_LINE`.
