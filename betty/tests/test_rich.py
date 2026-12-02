__lazy_modules__ = {"betty.rich"}

from betty.rich import Theme


class TestTheme:
    def test(self) -> None:
        Theme()
