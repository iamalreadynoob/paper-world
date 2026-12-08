# `errors.py`

Define the errors that the shell shows to the user.

- The shell shows the message of each error and continues.

## class `PaperWorldError`

Report a problem that the user can fix.

## class `UsageError`

Report a command that the user wrote incorrectly, or used at the wrong time.

## class `FormatError`

Report a document that does not obey its strict format.

- Hold all errors together, so that the user or the model can fix all of them in one step.

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `document` | str | Name of the document, for example `IDEA.md` | - |
| `errors` | list[str] | One message for each error | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `__init__` | public | None | Keep the document name and the errors |

### `__init__`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `document` | str | Name of the document | - |
| `errors` | list[str] | One message for each error | - |

#### Instructions

1. Set `self.document` to `document` and `self.errors` to `errors`.
2. Make the message: the document name, then one line for each error.
