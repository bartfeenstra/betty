"""
Enum data assertions.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.assertions",
    "betty.localizables.gettext",
    "betty.localizables.markup",
    "betty.pipeline",
    "enum",
    "typing",
}

from enum import Enum
from typing import Any

from betty.assertions import _HumanFacingValueError
from betty.localizables.gettext import _
from betty.localizables.markup import Paragraph, do_you_mean
from betty.pipeline import Inlet, Pipeline


def assert_enum[EnumT: Enum](options: type[EnumT]) -> Pipeline[Any, EnumT]:
    """
    Assert that a value is allowed by an enum, and return the enum value.
    """

    def _assert_enum(value: Any) -> Any:
        try:
            return options(value)
        except ValueError:
            raise _HumanFacingValueError(
                Paragraph(
                    _("Invalid option {value}.").format(value=str(value)),
                    do_you_mean(*[option.value for option in options]),
                )
            ) from None

    return Inlet(_assert_enum)
