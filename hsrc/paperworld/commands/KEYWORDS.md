# Keywords

## PRODUCE_DOCUMENT(kind, mode, path, inputs, check, merge)

### Description

Make, edit or clear one strict document with the model, then save the document.

- `merge` adds the data that the code knows, for example the paper metadata, to the data of the model.
- `check` gives the list of errors for the merged data.

### Instructions

1. Get the result from `paperworld.commands.documents.produce` with `kind`, `mode`, `path`, `inputs`, `check` and `merge`.
2. Write the result to `path` with `paperworld.commands.documents.write_document`.
3. Record the hash of the inputs for `path` in the project store.
4. Tell the user the path of the saved file.
