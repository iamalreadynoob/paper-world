# `summary.py`

The format of `SUMMARY.md`.

- The model gives the keys of `SCHEMA`. The code adds the paper metadata: `paper_id`, `authors`, `year` and `source`.
- A key result has a `claim` and a `value`. A technique has a `name`, a `how` and a `when`.
- The TL;DR has 3 sentences or fewer.
- The code also writes `metadata` with `paperworld.formats.metadata`, in the `Metadata` section after the title. The paper data stays in the front matter.
- The parser reads only the format version `FORMAT_VERSION`.

```markdown
---
paper_id: arxiv-2401.12345
title: <title>
authors: [<name>, ...]
year: 2024
source: <address>
---

# <title>

## Metadata

- **Format version**: 1
- **Models**: <model>, <model>
- **Tokens**: 12,345
- **Created**: 2026-12-08 14:02 UTC
- **Updated**: 2026-12-08 15:40 UTC

## TL;DR

<max 3 sentences>

## Problem

<paragraph>

## Method

<paragraph>

## Key results

- <claim>: <value>

## Limitations

- <item>

## Reusable techniques

- **<name>**: <how>; when to use: <when>
```

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `FILE_NAME` | str | File name of the document | `"SUMMARY.md"` |
| `FORMAT_VERSION` | int | Version of the format that this module writes and reads | `1` |
| `SECTIONS` | list[str] | `##` sections, in order | `["Metadata", "TL;DR", "Problem", "Method", "Key results", "Limitations", "Reusable techniques"]` |
| `SCHEMA` | dict | JSON schema of the model answer: `title`, `tldr`, `problem`, `method`, `key_results`, `limitations`, `techniques` | - |
| `META_KEYS` | list[str] | Front matter keys, in order | `["paper_id", "title", "authors", "year", "source"]` |
| `FULL_SCHEMA` | dict | JSON schema of the full data: `SCHEMA` and the metadata keys | - |
| `MAX_SENTENCES` | int | Largest number of sentences in the TL;DR | `3` |
| `WHEN_SEP` | str | Text between `how` and `when` in a technique line | `"; when to use: "` |
| `TECHNIQUE_LINE` | re.Pattern[str] | Pattern of a technique bullet | `\*\*(.+?)\*\*: (.+?); when to use: (.+)` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `merge` | public | dict | Add the paper metadata to the model answer |
| `check` | public | list[str] | Return the errors of summary data |
| `render` | public | str | Write summary data as `SUMMARY.md` text |
| `parse` | public | dict | Read `SUMMARY.md` text into summary data |

### `merge`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Model answer | - |
| `paper` | dict | Paper from the store | - |

#### Instructions

1. Set `paper_id`, `authors` and `year` from `paper`.
2. Set `source` to the `source_url` of `paper`, or to its `ref` when there is no address.
3. If `paper` has a title, use the title of `paper`. Otherwise, use the title of `data`.
4. Return the full data in the order of `FULL_SCHEMA`.

### `check`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Full summary data, with or without `metadata` | - |

#### Instructions

1. Get the errors from `check_schema` with `FULL_SCHEMA`, for the data without `metadata`. If there are errors, return them.
2. Add an error when the TL;DR has more than `MAX_SENTENCES` sentences.
3. Add an error for each claim that has `: `.
4. Add an error for each technique name that has `**`, and each `how` that has `WHEN_SEP`.
5. Return the errors.

### `render`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | dict | Full summary data, with `metadata` | - |

#### Instructions

1. Write the body with the template above. Write the `Metadata` section with `paperworld.formats.metadata.render`.
2. Return the body with the front matter from `join_frontmatter`.

### `parse`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `text` | str | `SUMMARY.md` text | - |

#### Instructions

1. @STRICT_PARSE(`text`, `FILE_NAME`):
   1. If the front matter keys are not `META_KEYS`, in order, raise `ValueError`. Read the values.
   2. Read the title line with `parse_title`. If the title is not the same as the front matter title, raise `ValueError`.
   3. Read the sections with `expect_sections` and `SECTIONS`.
   4. Read `Metadata` with `paperworld.formats.metadata.parse` and `FORMAT_VERSION`.
   5. Read `TL;DR`, `Problem` and `Method` as paragraphs, and `Limitations` as a bullet list.
   6. Split each `Key results` bullet at the first `: `.
   7. Read each `Reusable techniques` bullet with `match_line` and `TECHNIQUE_LINE`.
