# KNOWN_ISSUES.md syntax

`hsrc/KNOWN_ISSUES.md` lists the places where the code or the docs do not do what hsrc tells. `verifywarn` adds the issues. `verifyedit` and `sync` remove them when they fix them (see [skills.md](../../skills.md)).

## Template

```markdown
# Known issues

## `src/cleaning.py` · `SalesCleaner.clean`

- Found: 2026-11-26
- hsrc: Step 2 removes the rows that do not pass `SalesCleaner._is_valid`.
- src: `clean` does not remove the rows where `amount` is less than `min_amount`.
- Test: `tests/hsrc/test_cleaning.py::test_clean_removes_invalid_rows` fails.

## `docs/how-to/clean-sales.md` · Remove invalid rows

- Found: 2026-12-07
- hsrc: `SalesCleaner.clean` step 2 removes the rows below `min_amount`.
- docs: The page tells that `clean` keeps the rows below `min_amount` and marks them.
```

## Rules

1. There is one `KNOWN_ISSUES.md`, in the `hsrc/` root only. It is not a mirror file, and `SUMMARY.md` does not list it.
2. Header levels: `#` for `Known issues`, `##` for one issue.
3. The `##` header gives the Python file path and the member: `` `src/path.py` · `ClassName.method` ``. For a module function, give the function name only. For a difference in a `docs/` page, give the page path and the section title: `` `docs/path.md` · Section title ``.
4. Each issue has these bullets, in this order:
   - `Found`: the date of the first detection, as `YYYY-MM-DD`.
   - `hsrc`: what the Instructions tell, with the step number.
   - `src`: what the code does. For a `docs/` page, write `docs` in place of `src`: what the page tells. A wrong docstring is a `src` difference.
   - `Test`: the failed test, when there is one. Omit the bullet when there is no test.
5. One issue for one difference. When the same difference is found again, do not add it again.
6. When a skill fixes an issue, the skill removes the issue from the file. Git keeps the history. `verifyedit` fixes the `src` issues. `sync` fixes the `docs` issues, because the docs always follow hsrc.
7. A file with no issues holds only the `# Known issues` header.
