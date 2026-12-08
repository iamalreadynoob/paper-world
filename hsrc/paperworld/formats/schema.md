# `schema.py`

Check JSON data against a small JSON schema.

- The supported schema keys are `type`, `properties`, `required`, `additionalProperties`, `items`, `minItems`, `maxItems`, `minLength`, `maxLength`, `pattern`, `enum`, `minimum` and `maximum`.
- The same schemas go to the model as the answer format.

## Module

**Arguments**

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `PAPER_ID` | str | Pattern of a paper id | `"^[a-z]+-[A-Za-z0-9._-]+$"` |
| `_TYPES` | dict[str, tuple[type, ...]] | Python types of each JSON type name | - |

**Methods**

| Name | Scope | Returns | Description |
| --- | --- | --- | --- |
| `text` | public | dict | Return the schema of a string that is not empty |
| `text_list` | public | dict | Return the schema of a list of strings that are not empty |
| `check_schema` | public | list[str] | Return the errors of data against a schema |
| `_type_ok` | private | bool | Tell if a value has a JSON type |

### `text`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `max_length` | int \| None | Largest number of characters | `None` |

#### Instructions

1. Return a `string` schema with `minLength` 1, and with `maxLength` when `max_length` is not None.

### `text_list`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `min_items` | int | Smallest number of items | `0` |
| `max_items` | int \| None | Largest number of items | `None` |

#### Instructions

1. Return an `array` schema of `text` items with `minItems`, and with `maxItems` when `max_items` is not None.

### `check_schema`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `data` | Any | Data to check | - |
| `schema` | dict | Schema of the data | - |
| `path` | str | Path of the data in the full document, for the messages | `"$"` |

#### Instructions

1. If the type of `data` is not correct for `schema` with `_type_ok`, return one error with `path`. Stop.
2. If `schema` has `enum` and `data` is not in it, add an error.
3. For a string, check `minLength`, `maxLength` and `pattern`.
4. For an integer, check `minimum` and `maximum`.
5. For an array:
   1. Check `minItems` and `maxItems`.
   2. Check each item against `items`, with the index in the path.
6. For an object:
   1. Add an error for each key in `required` that `data` does not have.
   2. If `additionalProperties` is false, add an error for each key that is not in `properties`.
   3. Check each value against its schema in `properties`, with the key in the path.
7. Return the errors.

### `_type_ok`

#### Arguments

| Name | Type | Description | Value |
| --- | --- | --- | --- |
| `value` | Any | Value to check | - |
| `type_name` | str \| list[str] | JSON type name, or a list of names | - |

#### Instructions

1. Return true when `value` has one of the types. A bool is not an integer.
