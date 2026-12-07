# SUMMARY.md syntax

Each folder in `hsrc/` has one `SUMMARY.md`. The file tells what the folder is for, and what each object in the folder is for.

## Template

```markdown
# folder_name

- LOCK: Free text. Tell which part must not change, and why.

## Description

One short sentence: what is the folder for?

- Detail
- Detail

## Architecture

| Object | Kind | Description |
| --- | --- | --- |
| `cleaning.py` | file | One or two short sentences: what is the file for? |
| `reports` | folder | One or two short sentences: what is the folder for? |

### `cleaning.py`

One short sentence: what is the file for?

- Detail
- Detail

### `reports`

One short sentence: what is the folder for?

- Detail
```

## Rules

1. Header levels: `#` for the folder name, `##` for `Description` and `Architecture`, `###` for one section per object.
2. LOCK lines are optional. When present, they come directly after the `#` header. See [LOCK lines](README.md#lock-lines).
3. The Description answers only the question "what is it for?". Start with one short sentence, then give the details as bullet points.
4. The Architecture table has one row for each Python file and each subfolder. Use the Python file name (`cleaning.py`), not the mirror name. Do not list `SUMMARY.md`, `KEYWORDS.md` and `KNOWN_ISSUES.md`.
5. `Kind` is `file` or `folder`.
6. Each row has one `###` section with the same name. The sections are in the same order as the rows.
7. A `folder` section explains the subfolder at one level only. The `SUMMARY.md` of the subfolder explains its contents.
