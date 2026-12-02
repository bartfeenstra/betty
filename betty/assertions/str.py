"""
String data assertions.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.assertions",
    "betty.assertions.type",
    "betty.localizables.gettext",
    "betty.pipeline",
    "typing",
}

from typing import Any

from betty.assertions import _HumanFacingValueError
from betty.assertions.type import assert_type
from betty.localizables.gettext import _
from betty.pipeline import Inlet, Pipeline


def assert_str(
    *,
    exact_length: int | None = None,
    minimum_length: int | None = None,
    maximum_length: int | None = None,
) -> Pipeline[Any, str]:
    """
    Assert that a value is a Python ``str``.
    """

    def _assert_str(value: Any, /) -> str:
        string = assert_type(str)(value)
        actual = len(value)
        if exact_length is not None and actual != exact_length:
            raise _HumanFacingValueError(
                _("This must be {length} characters long.").format(
                    length=str(exact_length)
                )
            )
        if minimum_length is not None and actual < minimum_length:
            raise _HumanFacingValueError(
                _("This must be at least {length} characters long.").format(
                    length=str(minimum_length)
                )
            )
        if maximum_length is not None and actual > maximum_length:
            raise _HumanFacingValueError(
                _("This must be at most {length} characters long.").format(
                    length=str(maximum_length)
                )
            )
        return string

    return Inlet(_assert_str)
