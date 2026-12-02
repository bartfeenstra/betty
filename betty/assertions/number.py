"""
Numeric data assertions.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.assertions",
    "betty.assertions.if_else",
    "betty.assertions.type",
    "betty.localizables.gettext",
    "betty.pipeline",
    "typing",
}

from typing import Any

from betty.assertions import _HumanFacingValueError
from betty.assertions.if_else import assert_if_else
from betty.assertions.type import assert_type
from betty.localizables.gettext import _
from betty.pipeline import Inlet, Pipeline


def _assert_number(
    minimum: float | None = None, maximum: float | None = None
) -> Pipeline[float, float]:
    def __assert_number(value: float) -> float:
        if minimum is not None and value < minimum:
            raise _HumanFacingValueError(
                _("This must be at least {minimum}.").format(minimum=str(minimum))
            )
        if maximum is not None and value > maximum:
            raise _HumanFacingValueError(
                _("This must be at most {maximum}.").format(maximum=str(maximum))
            )
        return value

    return Inlet(__assert_number)


def assert_number(
    *, minimum: float | None = None, maximum: float | None = None
) -> Pipeline[Any, float]:
    """
    Assert that a value is a number (a Python ``int`` or ``float``).
    """
    return assert_if_else(assert_type(int), assert_type(float)) | _assert_number(
        minimum, maximum
    )
