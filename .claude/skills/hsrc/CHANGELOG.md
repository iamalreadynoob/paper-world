# Changelog

## 0.3.0 · 2026-12-07

- The skills keep a `docs/` folder parallel with hsrc: the traditional documentation for the users of the code. No new skill: each skill that changes hsrc also changes the matching docs pages, in the same run.
- The docs follow the common practice of the Python community: Sphinx with MyST Markdown, the Diátaxis sections, the API reference from Google-style docstrings through autodoc, a Keep a Changelog file and a Read the Docs configuration.
- New syntax file `syntax/docs-folder.md`: the docs structure, the map from each hsrc part to its docs part, the docstring rules, the page rules and the changelog rules.
- New script `scripts/docs_scaffold.py`: it makes the `docs/` starter files, and writes the API reference tree `docs/reference/api/` from `src/`.
- New linter checks `HS106` (a required docs file is missing) and `HS107` (the API reference pages are missing or out of date). The commit hook stops a commit on these errors. Upgrade: run `/hsrc:sync` in a project from 0.2.0.
- Docs pages can have LOCK lines, written as MyST comments: `% LOCK:`. The lock hook shows them, and warns before a hand edit of the API reference pages.
- `KNOWN_ISSUES.md` can hold differences between hsrc and a docs page. `sync` fixes them.

## 0.2.0 · 2026-11-27

- The root `hsrc/KEYWORDS.md` shows the pseudo keywords and the source keywords in two tables at the top. A developer sees all standard keywords and their meaning in the project.
- New script `scripts/keywords_table.py` writes and checks the tables. It marks pseudo keywords that the project overrides. It does not edit a file with LOCK lines.
- New linter check `HS105`: the pseudo keyword tables are missing or out of date. The commit hook stops a commit on this error.
- `init` writes the tables. `sync` updates them.
- `lock_lines` moved from `hook.py` to `lint.py`, so all scripts use one parser for LOCK lines.

## 0.1.0 · 2026-11-26

- First plugin structure: manifest, hooks, nine skills with their purpose (steps not written), and the `syntax/` folder.
- Hooks: show LOCK lines before an hsrc edit, lint after an hsrc edit, flag stale mirrors after a src edit, check the tree before `git commit`.
- Linter: tree checks `HS101`–`HS104`.
