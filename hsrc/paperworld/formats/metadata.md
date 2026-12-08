# `metadata.py`

The `Metadata` section that the documents put after their title.

- The metadata keys are `format_version`, `models`, `tokens`, `created` and `updated`.
- The code writes the metadata, not the model.
- Each format gives its own format version. The parser reads only that version.

```markdown
## Metadata

- **Format version**: 1
- **Models**: <model>, <model>
- **Tokens**: 12,345
- **Created**: 2026-12-08 14:02 UTC
- **Updated**: 2026-12-08 15:40 UTC
```

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `SECTION` | str | Name of the `##` section | `"Metadata"` |
| `TIME_FORMAT` | str | `strftime` format of the times, in UTC | `"%Y-%m-%d %H:%M UTC"` |
| `FIELDS` | dict[str, str] | Label of each metadata key, in order | `{"format_version": "Format version", "models": "Models", "tokens": "Tokens", "created": "Created", "updated": "Updated"}` |
| `LINE` | re.Pattern | Pattern of a metadata bullet | `^\*\*(.+?)\*\*: (.+)$` |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `render` | public | str | Write the metadata as a bullet list |
| `parse` | public | dict | Read the bullet list of the `Metadata` section |

### `render`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `metadata` | dict | Metadata with the keys of `FIELDS` | - |

#### Instructions

1. For each key of `FIELDS`, write one bullet `**<label>**: <value>`.
   1. Join the models with `, `.
   2. Write the tokens with a comma between each group of three digits.
2. Return the bullets with `paperworld.formats.markdown.render_bullets`.

### `parse`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `body` | str | Text of the `Metadata` section | - |
| `version` | int | Format version that the document must have | - |

#### Instructions

1. Read the bullets with `parse_bullets`, and each bullet with `LINE`.
2. @GUARD(the labels are the labels of `FIELDS`, in the same order, `ValueError`: list the expected labels).
3. @GUARD(the format version is `version`, `ValueError`: tell the found version and the version that paperworld reads).
4. Split the models at the commas. @GUARD(each model is not empty, `ValueError`).
5. Remove the commas from the tokens. @GUARD(the tokens are digits, `ValueError`).
6. @GUARD(`created` and `updated` obey `TIME_FORMAT`, `ValueError`). Keep them as text.
7. Return the metadata, with the keys of `FIELDS`.
