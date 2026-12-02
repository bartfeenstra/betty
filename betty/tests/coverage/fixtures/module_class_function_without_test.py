"""Provide fixtures for a source method without a matching test method."""

__lazy_modules__ = {"betty.typing"}

from betty.typing import Unreachable


class Src:
    """Provide a fixture source method."""

    def src(self) -> None:
        raise Unreachable


class TestSrc:
    pass  # pragma: no cover
