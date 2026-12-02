from __future__ import annotations

__lazy_modules__ = {"betty.date", "betty.entities.place_name"}

from betty.date import Date
from betty.entities.place_name import PlaceName


class TestPlaceName:
    def test_date(self) -> None:
        date = Date()
        sut = PlaceName("Ikke", date=date)
        assert sut.date is date

    def test_name(self) -> None:
        name = "Ikke"
        sut = PlaceName(name)
        assert sut.name == name
