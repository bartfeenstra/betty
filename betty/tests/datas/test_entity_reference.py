from __future__ import annotations

__lazy_modules__ = {"betty.datas.entity_reference", "betty.test_utils.entity"}

from betty.datas.entity_reference import EntityReference
from betty.test_utils.entity import DummyEntityOne


class TestEntityReference:
    def test_type(self) -> None:
        entity_type = DummyEntityOne.definition.id
        sut = EntityReference(entity_type, "123")
        assert sut.type == entity_type

    def test_id(self) -> None:
        entity_id = "123"
        sut = EntityReference(DummyEntityOne, entity_id)
        assert sut.id == entity_id
