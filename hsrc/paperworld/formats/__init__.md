# `__init__.py`

Find the format module of each document kind.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `DOCUMENTS` | dict[str, ModuleType] | Format module of each document kind: `idea`, `queries`, `summary`, `evaluation`, `actions` | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `get_format` | public | ModuleType | Return the format module of a document kind |

### `get_format`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `kind` | str | Document kind | - |

#### Instructions

1. Return the module from @DISPATCH(`kind`, `DOCUMENTS`).
