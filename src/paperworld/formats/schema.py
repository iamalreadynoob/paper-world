"""Check JSON data against a small JSON schema.

The supported schema keys are ``type``, ``properties``, ``required``,
``additionalProperties``, ``items``, ``minItems``, ``maxItems``,
``minLength``, ``maxLength``, ``pattern``, ``enum``, ``minimum`` and
``maximum``. The same schemas go to the model as the answer format.
"""

from __future__ import annotations

import re
from typing import Any

PAPER_ID: str = "^[a-z]+-[A-Za-z0-9._-]+$"

_TYPES: dict[str, tuple[type, ...]] = {
    "object": (dict,),
    "array": (list,),
    "string": (str,),
    "integer": (int,),
    "number": (int, float),
    "boolean": (bool,),
    "null": (type(None),),
}


def text(max_length: int | None = None) -> dict:
    """Return the schema of a string that is not empty.

    Args:
        max_length: Largest number of characters.
    """
    schema: dict[str, Any] = {"type": "string", "minLength": 1}
    if max_length is not None:
        schema["maxLength"] = max_length
    return schema


def text_list(min_items: int = 0, max_items: int | None = None) -> dict:
    """Return the schema of a list of strings that are not empty.

    Args:
        min_items: Smallest number of items.
        max_items: Largest number of items.
    """
    schema: dict[str, Any] = {"type": "array", "items": text(), "minItems": min_items}
    if max_items is not None:
        schema["maxItems"] = max_items
    return schema


def check_schema(data: Any, schema: dict, path: str = "$") -> list[str]:
    """Return the errors of data against a schema.

    Args:
        data: Data to check.
        schema: Schema of the data.
        path: Path of the data in the full document, for the messages.

    Returns:
        One message for each error, with the path of the wrong value.

    >>> check_schema({"a": 5}, {"type": "object", "required": ["a", "b"],
    ...     "properties": {"a": {"type": "string"}}})
    ['$: missing key "b"', '$.a: must be string']
    """
    type_name = schema.get("type")
    if type_name is not None and not _type_ok(data, type_name):
        return [
            f"{path}: must be {type_name if isinstance(type_name, str) else ' or '.join(type_name)}"
        ]
    errors: list[str] = []
    if "enum" in schema and data not in schema["enum"]:
        errors.append(f"{path}: must be one of {', '.join(map(str, schema['enum']))}")
    if isinstance(data, str):
        if len(data) < schema.get("minLength", 0):
            errors.append(
                f"{path}: must not be empty"
                if schema.get("minLength") == 1
                else f"{path}: needs at least {schema['minLength']} characters"
            )
        if "maxLength" in schema and len(data) > schema["maxLength"]:
            errors.append(f"{path}: has more than {schema['maxLength']} characters")
        if "pattern" in schema and not re.search(schema["pattern"], data):
            errors.append(f"{path}: {data!r} does not match {schema['pattern']}")
    if isinstance(data, int) and not isinstance(data, bool):
        if "minimum" in schema and data < schema["minimum"]:
            errors.append(f"{path}: must be {schema['minimum']} or more")
        if "maximum" in schema and data > schema["maximum"]:
            errors.append(f"{path}: must be {schema['maximum']} or less")
    if isinstance(data, list):
        if len(data) < schema.get("minItems", 0):
            errors.append(f"{path}: needs at least {schema['minItems']} items")
        if "maxItems" in schema and len(data) > schema["maxItems"]:
            errors.append(f"{path}: has more than {schema['maxItems']} items")
        if "items" in schema:
            for index, item in enumerate(data):
                errors.extend(check_schema(item, schema["items"], f"{path}[{index}]"))
    if isinstance(data, dict):
        properties = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in data:
                errors.append(f'{path}: missing key "{key}"')
        if schema.get("additionalProperties") is False:
            for key in data:
                if key not in properties:
                    errors.append(f'{path}: unknown key "{key}"')
        for key, sub_schema in properties.items():
            if key in data:
                errors.extend(check_schema(data[key], sub_schema, f"{path}.{key}"))
    return errors


def _type_ok(value: Any, type_name: str | list[str]) -> bool:
    names = [type_name] if isinstance(type_name, str) else type_name
    for name in names:
        if name in ("integer", "number") and isinstance(value, bool):
            continue
        if isinstance(value, _TYPES[name]):
            return True
    return False
