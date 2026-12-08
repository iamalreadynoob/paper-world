# `idea.py`

The format of `IDEA.md`.

- The data keys are `title`, `problem`, `goal`, `in_scope`, `out_of_scope`, `constraints`, `key_concepts`, `open_questions` and `criteria`.
- A key concept has a `term` and a `definition`. A criterion has an `id`, a `name` and a `description`.
- The criteria tell what a useful paper shows. The other documents refer to the criteria by id.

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

- **C1** <name>: <description>
```

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `FILE_NAME` | str | File name of the document | `"IDEA.md"` |
| `SECTIONS` | list[str] | `##` sections, in order | `["Problem", "Goal", "Scope", "Constraints", "Key concepts", "Open questions", "Evaluation criteria"]` |
| `SCHEMA` | dict | JSON schema of the data; 1 or more scope items and key concepts, 3 to 7 criteria | - |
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
| `data` | dict | Idea data | - |

#### Instructions

1. Get the errors from `paperworld.formats.schema.check_schema` with `SCHEMA`. If there are errors, return them.
2. Add an error when the criterion ids are not `C1`, `C2` and so on, in order.
3. Add an error for each criterion name that has `:`.
4. Add an error for each key concept term that has `**`.
5. Return the errors.

### `render`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Idea data | - |

#### Instructions

1. Write the document with the template above. Write each list with `paperworld.formats.markdown.render_bullets`.
2. Return the text.

### `parse`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | `IDEA.md` text | - |

#### Instructions

1. @STRICT_PARSE(`text`, `FILE_NAME`):
   1. Read the title with `parse_title` and the prefix `Idea: `.
   2. Read the `##` sections with `split_sections` and `expect_sections` with `SECTIONS`. Check that no text comes before them with `no_preamble`.
   3. Read `Problem` and `Goal` as paragraphs.
   4. Read the `###` sections `In scope` and `Out of scope` of `Scope` as bullet lists, also with `no_preamble`.
   5. Read `Constraints` and `Open questions` as bullet lists.
   6. Read each bullet of `Key concepts` with `CONCEPT_LINE`, and each bullet of `Evaluation criteria` with `CRITERION_LINE`.
