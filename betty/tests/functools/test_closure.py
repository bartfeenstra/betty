__lazy_modules__ = {"betty.functools.closure", "types"}

from types import CellType

from betty.functools.closure import replace


def test_replace() -> None:
    value = False
    f = lambda: value
    assert replace(f, "value", True, False) == (CellType(True),)


def test_replace__without_cell() -> None:
    value = False
    f = lambda: value
    assert replace(f, "not_value", True, False) == (CellType(False),)


def test_replace__with_invalid_original_value() -> None:
    value = False
    f = lambda: value
    assert replace(f, "value", True, None) == (CellType(False),)
