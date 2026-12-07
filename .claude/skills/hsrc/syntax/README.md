# hsrc syntax

This folder defines the syntax of all hsrc files. Agents and the linter read these files before they write or check hsrc.

Sources: `SYNTAX_PROPOSAL.MD`, with the Instructions rules from `DESIGN_GUIDELINES.md`.

## Files

| File | Defines |
| --- | --- |
| [summary-file.md](summary-file.md) | The `SUMMARY.md` file of each hsrc folder |
| [keywords-file.md](keywords-file.md) | The `KEYWORDS.md` file of each hsrc folder: parameters, scope and override |
| [source-file.md](source-file.md) | The mirror file of each Python file: header levels and tables |
| [instructions.md](instructions.md) | The Instructions section: writing rules, keywords in steps, nested steps |
| [pseudo-keywords.md](pseudo-keywords.md) | The standard keywords that every hsrc file can use (draft) |
| [known-issues-file.md](known-issues-file.md) | The `KNOWN_ISSUES.md` file: differences between hsrc and src |
| [docs-folder.md](docs-folder.md) | The `docs/` folder: the traditional documentation that goes parallel with hsrc |

The skills that read and write these files are in [skills.md](../../skills.md).

## Core rules

1. All Python code lives in `src/`.
2. Every `.py` file has one mirror `.md` file in `hsrc/`, with the same relative path and the same name.
3. Every folder in `hsrc/`, the `hsrc/` root included, has one `SUMMARY.md` and one `KEYWORDS.md`. These two files are hsrc files only. They never go in `src/`.
4. A `SUMMARY.md` explains only the objects in its own folder. It does not explain the contents of subfolders.
5. All free text follows ASD-STE principles and maximizes keyword use. See [instructions.md](instructions.md).
6. Every hsrc file can have LOCK lines. See [LOCK lines](#lock-lines).
7. The `hsrc/` root has one `KNOWN_ISSUES.md`. See [known-issues-file.md](known-issues-file.md).
8. The project has one `docs/` folder: Sphinx documentation for the users of the code. hsrc and `docs/` go parallel. A skill that changes hsrc also changes the matching `docs/` pages, in the same run. See [docs-folder.md](docs-folder.md).

## Notation

| Notation | Meaning | Example |
| --- | --- | --- |
| `@NAME` | A keyword, defined in `pseudo-keywords.md` or in a `KEYWORDS.md` file | Clean `df` with @CLEAN_TABLE. |
| `@NAME(...)` | A keyword with arguments | Return the table from @LOAD_FILE(`path`, csv). |
| `- LOCK:` | A part of the file that agents and scripts must not change | `- LOCK: Do not change the Instructions of clean.` |
| `% LOCK:` | The same, in a `docs/` page | `% LOCK: Do not change the Install section.` |
| `` `text` `` | A name or a path from the code | `TextHandler.clean` |

- Keyword names use uppercase letters, digits and underscores only (`@[A-Z][A-Z0-9_]*`).
- Text in backticks is code. The parser does not read `@` in backticks as a keyword, so a decorator such as `@property` is safe.
- In a table cell, write `|` as `\|`, also in backticks: `Path \| None`.

## LOCK lines

A person uses LOCK lines to protect parts of an hsrc file from agents and scripts.

```markdown
# `cleaning.py`

- LOCK: Do not change the Instructions of `SalesCleaner._is_valid`. The lower-limit rule is final.
- LOCK: Do not change the Description cells of the `read_sales` Arguments table.
```

1. LOCK lines are optional. When a file has LOCK lines, they come directly after the `#` header, before all other text.
2. Each LOCK line starts with `- LOCK:`. Then free text tells which part must not change, and why.
3. A file can have more than one LOCK line. Put them one after the other.
4. Only a person writes, changes or removes a LOCK line.
5. Agents and scripts do not change a locked part. When the code changes and a locked part becomes stale, they report the problem and do not edit the part.
6. A script cannot read free text. Thus a script does not edit a file that has LOCK lines. The script reports the changes, and an agent applies them outside the locked parts.
7. Pages in `docs/` use `% LOCK:` in place of `- LOCK:`. See [docs-folder.md](docs-folder.md#lock-lines-in-docs).

## Open questions

- [ ] Pseudo keyword list: review [pseudo-keywords.md](pseudo-keywords.md), then remove, rename or add keywords.
- [ ] Keyword arguments: positional and named, as in Python. Keep this, or write the values in the sentence only?
- [ ] Reference functions: `DESIGN_GUIDELINES.md` binds each keyword to a function in `src/patterns/`. Keep this rule, or drop it?
- [ ] Hash and status line (`<!-- src-hash: ... | status: ... -->`) from `DESIGN_GUIDELINES.md`: add it to each method section?
- [ ] Returns and Contract tables from `DESIGN_GUIDELINES.md`: add them to each method section? Now the return type is only in the Methods table.
- [ ] The module-level and class-level `Arguments` tables hold variables and attributes, not arguments. Rename them (for example `Variables`, `Attributes`)?
- [ ] "Maximize keyword use" against readability: how many keywords in one step is too many?
- [ ] Header rules for properties, decorators, async methods and nested classes.
