"""Small JSON path reader for contract assertions.

Supported syntax: $.field, $.field.nested, $[0], $.items[0].id.
"""

from __future__ import annotations

from typing import Any


class JsonPathError(ValueError):
    """Raised when a JSON path cannot be parsed or resolved."""


MISSING = object()


def read_path(document: Any, path: str) -> Any:
    current = document
    for token in tokenize(path):
        if isinstance(token, str):
            if not isinstance(current, dict) or token not in current:
                return MISSING
            current = current[token]
        else:
            if not isinstance(current, list) or token < 0 or token >= len(current):
                return MISSING
            current = current[token]
    return current


def tokenize(path: str) -> list[str | int]:
    if not path or path[0] != "$":
        raise JsonPathError("JSON path must start with '$'.")
    tokens: list[str | int] = []
    i = 1
    while i < len(path):
        char = path[i]
        if char == ".":
            i += 1
            start = i
            while i < len(path) and path[i] not in ".[":
                i += 1
            name = path[start:i]
            if not name:
                raise JsonPathError(f"Empty field name in JSON path: {path}")
            tokens.append(name)
        elif char == "[":
            end = path.find("]", i)
            if end == -1:
                raise JsonPathError(f"Unclosed array index in JSON path: {path}")
            raw_index = path[i + 1 : end]
            if not raw_index.isdigit():
                raise JsonPathError(f"Array index must be a non-negative integer: {path}")
            tokens.append(int(raw_index))
            i = end + 1
        else:
            raise JsonPathError(f"Unexpected JSON path token at position {i}: {path}")
    return tokens
