"""
Integer data types.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.assertions.int", "betty.porters.callback"}

from typing import TYPE_CHECKING, final

from betty.assertions.int import assert_int
from betty.data import DataDefinition
from betty.porters.callback import CallbackPorter

if TYPE_CHECKING:
    from betty.localizer import AnyLocalizable


@final
class IntDefinition(DataDefinition[int]):
    """
    An integer data definition.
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
            porter=CallbackPorter[int](assert_int(), int),
        )
