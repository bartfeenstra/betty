"""
Color data.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty",
    "betty.assertions.str",
    "betty.exception",
    "betty.localizables.gettext",
    "betty.localizables.markup",
    "betty.porters.callback",
    "betty.sample",
}

import re
from typing import TYPE_CHECKING, Final, final

from betty import samples
from betty.assertions.str import assert_str
from betty.data import DataDefinition
from betty.exception import HumanFacingException
from betty.localizables.gettext import _
from betty.localizables.markup import Quote
from betty.porters.callback import CallbackPorter
from betty.sample import Sample

if TYPE_CHECKING:
    from betty.localizer import AnyLocalizable

_hex_pattern: Final[re.Pattern[str]] = re.compile(r"^#[a-zA-Z0-9]{6}$")


def _assert_hex(color: str) -> str:
    if not _hex_pattern.match(color):
        raise HumanFacingException(
            _(
                "{invalid_color} is not a valid hexadecimal color, such as {example_color}."
            ).format(invalid_color=Quote(color), example_color=Quote(samples.color_hex))
        )
    return color


@final
class ColorDefinition(DataDefinition[str]):
    """
    Define a color.
    """

    def __init__(self, *, label: AnyLocalizable | None = None):
        super().__init__(
            label=label or _("Color"),
            description=_("A hexadecimal color, such as {example_color}").format(
                example_color=Quote(samples.color_hex)
            ),
            samples=Sample(lambda: "#ff0000", label="Default"),
            porter=CallbackPorter[str](assert_str() | _assert_hex, str),
        )
