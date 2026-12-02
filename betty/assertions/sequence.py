"""
Sequence data assertions.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.assertions.type",
    "betty.exception",
    "betty.operator",
    "betty.pipeline",
    "collections.abc",
}

from collections.abc import Callable, Sequence
from typing import Any, overload

from betty.assertions.type import assert_type
from betty.exception import reraise_with_locator
from betty.operator import Index
from betty.pipeline import Inlet, Pipeline


@overload
def assert_sequence(value_assertion: None = None, /) -> Pipeline[Any, Sequence[Any]]:
    pass


@overload
def assert_sequence[ReturnT](
    value_assertion: Callable[[Any], ReturnT], /
) -> Pipeline[Any, Sequence[ReturnT]]:
    pass


def assert_sequence[ReturnT](
    value_assertion: Callable[[Any], ReturnT] | None = None, /
):
    """
    Assert that a value is a sequence.

    Optionally assert that values are of a given type.
    """

    def _assert_sequence(value: Any, /) -> Sequence[ReturnT]:
        sequence = assert_type(Sequence)(value)
        if value_assertion is None:
            return sequence
        asserted_sequence = []
        for value_index, value_value in enumerate(sequence):
            with reraise_with_locator(Index(value_index)):
                asserted_sequence.append(value_assertion(value_value))
        return asserted_sequence

    return Inlet(_assert_sequence)
