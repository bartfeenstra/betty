__lazy_modules__ = {"betty.inspect", "typing"}

from typing import Any

import pytest

from betty.collections.mapping.dict import FrozenDict
from betty.inspect import is_runtime_checkable_mapping, is_runtime_checkable_sequence


@pytest.mark.parametrize(
    ("expected", "value"),
    [
        (True, ()),
        (True, (False,)),
        (True, []),
        (True, [False]),
        (False, object),
        (False, object()),
        (False, FrozenDict()),
        (False, {}),
    ],
)
def test_is_runtime_checkable_sequence(expected: bool, value: Any) -> None:
    assert is_runtime_checkable_sequence(value) is expected


@pytest.mark.parametrize(
    ("expected", "value"),
    [
        (True, FrozenDict()),
        (True, FrozenDict({False: False})),
        (True, FrozenDict({False: {}})),
        (True, {}),
        (True, {False: False}),
        (True, {False: {}}),
        (False, object),
        (False, object()),
        (False, ()),
    ],
)
def test_is_runtime_checkable_mapping(expected: bool, value: Any) -> None:
    assert is_runtime_checkable_mapping(value) is expected
