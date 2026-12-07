# Source file syntax

Each Python file in `src/` has one mirror file in `hsrc/`. The mirror file explains the module, its classes and its methods.

## Header levels

Each header level holds one kind of part. A reader and a parser find each part at the same level in every file.

| Level | Holds |
| --- | --- |
| `#` | The Python file name |
| `##` | `Module`, or `class ClassName` |
| `###` | One method or function |
| `####` | `Arguments` and `Instructions` of the method |

A method is always at `###`, in a class or in the module.

## Template

```markdown
# `cleaning.py`

- LOCK: Do not change the Instructions of `SalesCleaner._is_valid`. The lower-limit rule is final.

Clean raw sales data before analysis.

- Read the raw sales CSV from disk.
- Remove the rows that are not valid for reports.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `MIN_AMOUNT` | float | Smallest valid sale amount | @ENV `0.0` |

**Instructions**

1. @CONSTRUCT.

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `read_sales` | public | pd.DataFrame | Read the raw sales file into a table |

### `read_sales`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `path` | Path | Raw sales CSV to read | @USER |
| `encoding` | str | Text encoding of the file | `"utf-8"` |

#### Instructions

1. Return the table from @LOAD_FILE(`path`, csv, encoding=`encoding`).

## class `SalesCleaner`

Remove the sale rows that are not valid for reports.

- Use `MIN_AMOUNT` as the default lower limit.

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `min_amount` | float | Smallest valid sale amount for this cleaner | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `__init__` | public | None | Set the lower limit for sale amounts |
| `clean` | public | pd.DataFrame | Remove the rows that are not valid |
| `_is_valid` | private | bool | Compare one row with the lower limit |

### `__init__`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `min_amount` | float | Smallest valid sale amount | `MIN_AMOUNT` |

#### Instructions

1. Set `self.min_amount` to `min_amount`.

### `clean`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `df` | pd.DataFrame | Raw sales table | - |

#### Instructions

1. Clean `df` with @CLEAN_TABLE.
2. Remove the rows that do not pass `SalesCleaner._is_valid`.
3. Return the remaining rows.

### `_is_valid`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `row` | pd.Series | One sale row | - |

#### Instructions

1. Return true when `row.amount` is equal to or more than `self.min_amount`.
```

## Rules

**File and summary**

1. The `#` header is the Python file name.
2. LOCK lines are optional. When present, they come directly after the `#` header. See [LOCK lines](README.md#lock-lines).
3. The text under the `#` header answers only the question "what is the file for?". Start with one short sentence, then give the details as bullet points. The text under a `## class` header follows the same rule for the class.

**Sections**

4. `## Module` comes first. Then one `## class` section for each class, in source order.
5. Omit `## Module` when the module has no module-level names and no functions.
6. The **Arguments** table of `## Module` lists the module-level names. The **Arguments** table of a class lists the class attributes and the attributes that `__init__` sets.
7. Omit an **Arguments** or **Methods** table of `## Module` or of a class when the table has no rows.
8. `## Module` can have an **Instructions** list between the **Arguments** table and the **Methods** table. It tells what the module does when Python imports it, for example @CONSTRUCT. Omit the list when the module does nothing at import.
9. The **Methods** table has one row for each `###` section below it, in the same order. The `###` sections are in source order.
10. Every method section has both `#### Arguments` and `#### Instructions`. When a method has no arguments, write `None.` under `#### Arguments`.
11. Do not list `self` and `cls` as arguments.

**Names, types and values**

12. Write code names in backticks, in headers too: `` ### `clean` ``. Backticks stop Markdown from reading `__init__` as bold text.
13. Write the type exactly as the type hint in the code (`list[str]`, `Path \| None`). Type hints are required in `src/`.
14. `Scope` is `private` when the name starts with `_`. Else `Scope` is `public`.
15. `Value` holds the default value from the code, or `-` when there is no default. When the value comes from outside the code, write a source keyword before the default: `@ENV "utf-8"`, or `@USER` alone. See [pseudo-keywords.md](pseudo-keywords.md#source-keywords).
