from __future__ import annotations

__lazy_modules__ = {"betty.data", "betty.datas.optional", "betty.porters.optional"}

from betty.data import DataDefinition
from betty.datas.optional import OptionalDefinition
from betty.porters.optional import OptionalPorter


class TestOptionalDefinition:
    def test_porter(self) -> None:
        sut = OptionalDefinition(DataDefinition(label="-"))
        assert isinstance(sut.try_porter, OptionalPorter)
