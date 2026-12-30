"""
Closure tools.
"""

from __future__ import annotations

__lazy_modules__ = {"types", "typing"}

from types import CellType, FunctionType
from typing import Any, cast


def replace(
    f: FunctionType,
    name: str,
    new_value: Any,
    expected_original_value: Any,
    /,
) -> tuple[CellType, ...] | None:
    """
    Update a function's cell to a new value, optionally asserting the original value first.
    """
    try:
        index = f.__code__.co_freevars.index(name)
    except ValueError:
        return f.__closure__
    closure = cast(tuple[CellType, ...], f.__closure__)
    cell = closure[index]
    value = cell.cell_contents
    if value == expected_original_value:
        value = new_value
    return (*closure[: index - 1], CellType(value), *closure[index + 1 :])
