"""
Integral number assertions.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.assertions.number", "betty.assertions.type"}

from typing import TYPE_CHECKING, Any

from betty.assertions.number import _assert_number
from betty.assertions.type import assert_type

if TYPE_CHECKING:
    from betty.pipeline import Pipeline


def assert_int(
    *, minimum: float | None = None, maximum: float | None = None
) -> Pipeline[Any, int]:
    """
    Assert that a value is a Python ``int``.
    """
    return assert_type(int) | _assert_number(minimum, maximum)
