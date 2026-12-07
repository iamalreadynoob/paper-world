# Instructions syntax

The Instructions section tells what a method or a keyword does, as numbered steps. The text is free, but the writing rules and the keywords control it. Free text gives flexibility. The fixed rules and keywords give the same reading every time.

## Writing rules

The rules combine clean-writing practice with ASD-STE principles.

1. Write one instruction in each step. A keyword counts as one instruction, also when it covers many steps.
2. Procedural sentences: 20 words or fewer. Descriptive sentences (Description cells, summaries): 25 words or fewer.
3. Use the active voice and the imperative.
4. Use only words from the approved word list. Use one word for one meaning.
5. Do not use "it" or "this" when the noun is not clear.
6. Write names from the code (arguments, attributes, columns, paths) in backticks.
7. Maximize keyword use. When a keyword covers the action, use the keyword. A keyword can stand anywhere in the step.

Build the approved word list from the vocabulary of the project, with STE principles as the guide. Do not copy the official ASD-STE100 dictionary, because it has its own distribution terms.

## Keywords in steps

A keyword names a process of more than one step (see [pseudo-keywords.md](pseudo-keywords.md)). Simple actions, such as "set", "return" or "remove", are words from the approved word list, not keywords.

```markdown
1. Clean `df` with @CLEAN_TABLE.
2. Save the clean table with @SAVE_FILE(`df`, `out_path`, csv).
3. Return the rows from @DB_READ(`query`) as a list.
```

## Nested steps

Some steps hold sub-steps:

- A condition or a loop, written with approved words: "If ...:", "Otherwise:", "For each ... in ...:", "While ...:".
- A keyword that wraps nested steps, such as @RETRY or @USING.

End the step with a colon. Write the sub-steps as a nested numbered list, indented by three spaces.

```markdown
1. Set `total` to 0.
2. For each `row` in `rows`:
   1. If `row.amount` is less than 0:
      1. Log a warning with `row.id`.
      2. Go to the next row.
   2. Add `row.amount` to `total`.
3. Return `total`.
```

```markdown
1. @RETRY(times=5):
   1. Get the price list with @HTTP_REQUEST(GET, `price_url`).
2. Save the price list with @SAVE_FILE(`prices`, `out_path`, json).
```

## References to other code

Write the path of the target in backticks.

- Target in the same file: `ClassName.method`, or `function`.
- Target in a different file: the dotted path from `src/`, for example `reports.build_report.ReportBuilder.build`.

```markdown
1. Clean `text` with `TextHandler.clean`.
```
