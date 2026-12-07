# KEYWORDS.md syntax

Each folder in `hsrc/` has one `KEYWORDS.md`. The file defines the keywords that the folder and its subfolders can use. The keywords in [pseudo-keywords.md](pseudo-keywords.md) are available everywhere, without a definition in a `KEYWORDS.md`.

## Template

```markdown
# Keywords

- LOCK: Free text. Tell which part must not change, and why.

## KEYWORD_NAME(required_param, optional_param=default)

### Description

One short sentence: what is the keyword for?

- Detail
- Detail

### Instructions

1. Step that the keyword covers.
2. Step that the keyword covers.
3. Step that the keyword covers.
```

## Rules

1. Header levels: `#` for `Keywords`, `##` for the keyword name, `###` for `Description` and `Instructions`.
2. LOCK lines are optional. When present, they come directly after the `#` header. See [LOCK lines](README.md#lock-lines).
3. Write the keyword name without `@` in its header. Write `@` only where you use the keyword.
4. A keyword is a name for a process of more than one step. Do not make a keyword for one Python statement.
5. The Description answers only the question "what is it for?". Start with one short sentence, then give the details as bullet points.
6. The Instructions follow [instructions.md](instructions.md). They can use other keywords and nested steps.
7. A keyword can wrap nested steps from the place where it is used. In its Instructions, the step "Run the nested steps." shows where the nested steps go.
8. A keyword must not use itself, directly or through other keywords.
9. A `KEYWORDS.md` with no keywords holds only the `# Keywords` header. The root `hsrc/KEYWORDS.md` also holds the pseudo keyword tables.

## Root KEYWORDS.md

The root `hsrc/KEYWORDS.md` starts with two tables: the pseudo keywords and the source keywords. Thus a developer sees all standard keywords and their meaning in the project, without the plugin files.

```markdown
# Keywords

- LOCK: Free text. Tell which part must not change, and why.

<!-- hsrc:pseudo-keywords start · plugin 0.3.0 -->

**Pseudo keywords.** Every hsrc file can use these keywords. ...

| Keyword | Wraps | Meaning |
| --- | --- | --- |
| @LOAD_FILE(path, format, encoding="utf-8") |  | Read a file and change its content into data. |
| @RETRY(times=3, wait=1) | yes | Run steps again after a temporary failure. Overridden below. |
| ... |  |  |

**Source keywords.** Use these only in the `Value` column of an Arguments table.

| Keyword | Meaning | Common Python forms |
| --- | --- | --- |
| @USER | The value comes from user input | `input()`, a form field |
| ... |  |  |

<!-- hsrc:pseudo-keywords end -->

## RETRY(times=3, wait=1)

### Description
...
```

1. The tables go between the two marker comments, after the `#` header and the LOCK lines.
2. A script writes the tables from [pseudo-keywords.md](pseudo-keywords.md): `scripts/keywords_table.py` in the plugin. Do not edit the tables by hand.
3. `init` writes the tables. `sync` updates them when the plugin version changes, or when a keyword in the file overrides a pseudo keyword.
4. The `Meaning` column is the first sentence of the Description of each keyword.
5. To change a pseudo keyword for the project, define it again below the tables. Its row then ends with "Overridden below.".
6. The tables are not keyword definitions. The parser reads definitions only from `##` headers.
7. Only the root `KEYWORDS.md` has the tables.
8. The linter shows `HS105` when the tables are missing or out of date.

## Parameters

1. Write the parameters in parentheses after the name in the header. A parameter with `=value` is optional. A parameter without a value is required.
2. A keyword with no parameters has no parentheses in the header.
3. In the Instructions of the keyword, write each parameter name in backticks.
4. Where you use the keyword, write the required arguments first, in order. Then write the optional arguments by name. Omit an optional argument to use its default.

```markdown
Return the table from @LOAD_FILE(`path`, csv).
Return the table from @LOAD_FILE(`path`, csv, encoding="latin-1").
@RETRY(times=5):
```

## Scope and override

Keywords use folder scope. A keyword in a child folder overrides the keyword with the same name in a parent folder. The child definition replaces the parent definition fully, in the child folder and in all folders below it. This is polymorphism: one keyword name gives different steps in different folders. A `KEYWORDS.md` can also override a pseudo keyword.

To find the meaning of `@NAME` in an hsrc file:

1. Look in the `KEYWORDS.md` of the folder of the file.
2. If `NAME` is not there, look in the `KEYWORDS.md` of the parent folder.
3. Continue up to the root `hsrc/KEYWORDS.md`.
4. If `NAME` is not there, look in [pseudo-keywords.md](pseudo-keywords.md).
5. The first definition found is the meaning. If no definition is found, the linter shows an error.

**Example**

`hsrc/KEYWORDS.md`:

```markdown
## CLEAN_SALES(table)

### Description

Remove the sale rows that cannot be used.

### Instructions

1. Clean `table` with @CLEAN_TABLE.
2. Remove the rows where `customer_id` is empty.
```

`hsrc/reports/KEYWORDS.md`:

```markdown
## CLEAN_SALES(table)

### Description

Remove the sale rows that cannot be used in a report.

### Instructions

1. Clean `table` with @CLEAN_TABLE.
2. Remove the rows where `customer_id` is empty.
3. Remove the rows where `amount` is less than 0.
```

| File that uses `@CLEAN_SALES` | Definition used |
| --- | --- |
| `hsrc/cleaning.md` | `hsrc/KEYWORDS.md` |
| `hsrc/reports/build_report.md` | `hsrc/reports/KEYWORDS.md` |
| `hsrc/reports/charts/bar_chart.md` | `hsrc/reports/KEYWORDS.md` (nearest parent) |

Because of rule 8, an override cannot use the parent definition by name. Copy the parent steps that you need, as steps 1 and 2 in the example show.
