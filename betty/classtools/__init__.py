"""
Tools to create new classes and objects.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from types import FunctionType


def update_method_cell_class(
    method: FunctionType, new_cls: type, old_cls: type, /
) -> None:
    """
    Update a method's ``__class__`` cell to reference ``new_cls`` instead of ``old_cls``.
    """
    try:
        cell_index = method.__code__.co_freevars.index("__class__")
    except ValueError:
        return
    cell = method.__closure__[cell_index]  # ty: ignore[not-subscriptable]
    try:
        current_cls = cell.cell_contents
    except ValueError:
        return
    if current_cls is old_cls:
        cell.cell_contents = new_cls
