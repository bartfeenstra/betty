__lazy_modules__ = {"betty.warnings", "pytest"}

import pytest

from betty.warnings import BettyDeprecationWarning, deprecate, deprecated


def test_deprecate() -> None:
    with pytest.warns(BettyDeprecationWarning):
        deprecate("oh noes")


class TestDeprecated:
    def test(self) -> None:
        @deprecated("oh noes")
        def _deprecated(sentinel: object) -> object:
            return sentinel

        sentinel = object()
        with pytest.warns(BettyDeprecationWarning):
            actual = _deprecated(sentinel)
        assert actual is sentinel
