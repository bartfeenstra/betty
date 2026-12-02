"""
String data types.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.assertions.str", "betty.porters.callback"}

from typing import TYPE_CHECKING, final

from betty.assertions.str import assert_str
from betty.data import DataDefinition
from betty.porters.callback import CallbackPorter

if TYPE_CHECKING:
    from betty.localizer import AnyLocalizable


@final
class StrDefinition(DataDefinition[str]):
    """
    A string data definition.
    """

    def __init__(
        self,
        *,
        label: AnyLocalizable,
        description: AnyLocalizable | None = None,
    ):
        super().__init__(
            label=label,
            description=description,
            porter=CallbackPorter(assert_str(), str),
        )
