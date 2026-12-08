# Keywords

## STRICT_PARSE(text, document)

### Description

Read the text of one strict document into data, and check the data.

- Each format module gives its own steps for the body. This keyword wraps them.

### Instructions

1. Split `text` into front matter and body with `paperworld.formats.markdown.split_frontmatter`.
2. Run the nested steps.
3. If a step finds a structure error, raise `FormatError` with `document` and the error.
4. Check the data with the `check` function of the module.
5. If the check gives errors, raise `FormatError` with `document` and all errors.
6. Return the data.
