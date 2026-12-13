"""Narrow raw container contents to object before a packet reader interprets them.

The outer shape says nothing about element types. A list is a wire array,
while a tuple is also accepted by readers that take a model dump.
"""

from typing import TypeGuard


def is_array(value: object) -> TypeGuard[list[object]]:
    return isinstance(value, list)


def is_record(value: object) -> TypeGuard[dict[object, object]]:
    return isinstance(value, dict)


def is_array_or_tuple(value: object) -> TypeGuard[list[object] | tuple[object, ...]]:
    return isinstance(value, (list, tuple))


def is_tuple(value: object) -> TypeGuard[tuple[object, ...]]:
    return isinstance(value, tuple)


def is_integer(value: object) -> TypeGuard[int]:
    """An integer supplied by a caller or the wire, excluding JSON booleans."""
    return isinstance(value, int) and not isinstance(value, bool)
