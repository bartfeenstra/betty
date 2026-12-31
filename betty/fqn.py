"""
Fully-qualified name handling.
"""

from __future__ import annotations

__lazy_modules__ = {"types", "typing"}

from types import ModuleType
from typing import Any


def fqn(target: Any, /) -> str:
    """
    Get the fully qualified name of something.
    """
    if isinstance(target, ModuleType):
        return target.__name__
    if not hasattr(target, "__module__") or not hasattr(target, "__qualname__"):
        target = type(target)
    return f"{target.__module__}:{target.__qualname__}"


# @todo Do we use this still?
def relative_to(root: str, other: str | None, /) -> bool:
    """
    Test if a fully qualified name is contained within the root.
    """
    if other is None:
        return False
    if other == root:
        return True
    if other.startswith(root + "."):
        return True
    return other.startswith(root + ":")
