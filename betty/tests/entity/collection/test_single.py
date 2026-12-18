from __future__ import annotations

__lazy_modules__ = {"betty.entity.collection.single", "betty.test.entity", "typing"}

from typing import Any

import pytest

from betty.entity.collection.single import SingleTypeEntityCollection
from betty.test.entity import DummyEntityOne


class TestSingleTypeEntityCollection:
    async def test_add(self) -> None:
        sut = SingleTypeEntityCollection()
        entities = (DummyEntityOne(), DummyEntityOne(), DummyEntityOne())
        sut.add(*entities)
        assert list(sut) == list(entities)

    async def test_add_with_duplicate_entities(self) -> None:
        sut = SingleTypeEntityCollection()
        entities = (DummyEntityOne(), DummyEntityOne(), DummyEntityOne())
        sut.add(entities[0], entities[1], entities[0], entities[2])
        assert list(sut) == list(entities[0:3])

    async def test_remove(self) -> None:
        sut = SingleTypeEntityCollection()
        entities = (DummyEntityOne(), DummyEntityOne(), DummyEntityOne())
        sut.add(*entities)
        first = entities[0]
        sut.add(*entities)
        sut.remove(first)
        assert list(sut) == list(entities[1:])
        sut.remove(*entities)
        assert list(sut) == []

    async def test___delitem____by_entity(self) -> None:
        sut = SingleTypeEntityCollection()
        entities = (DummyEntityOne(), DummyEntityOne(), DummyEntityOne())
        sut.add(*entities)
        first = entities[0]
        sut.add(*entities)
        del sut[first]
        assert list(sut) == list(entities[1:])

    async def test___contains____by_entity(self) -> None:
        sut = SingleTypeEntityCollection()
        entity = DummyEntityOne()
        sut.add(entity)
        assert entity in sut
        assert DummyEntityOne() not in sut

    @pytest.mark.parametrize(
        "value",
        [
            True,
            False,
            [],
        ],
    )
    async def test___contains____by_unsupported_type(self, value: Any) -> None:
        sut = SingleTypeEntityCollection()
        assert value not in sut

    async def test___len__(self) -> None:
        sut = SingleTypeEntityCollection()
        entities = (DummyEntityOne(), DummyEntityOne(), DummyEntityOne())
        assert len(sut) == 0
        sut.add(*entities)
        assert len(sut) == len(entities)

    async def test___iter__(self) -> None:
        sut = SingleTypeEntityCollection()
        entities = (DummyEntityOne(), DummyEntityOne(), DummyEntityOne())
        assert list(iter(sut)) == []
        sut.add(*entities)
        assert list(iter(sut)) == list(entities)

    async def test_clear(self) -> None:
        sut = SingleTypeEntityCollection()
        entities = (DummyEntityOne(), DummyEntityOne(), DummyEntityOne())
        sut.add(*entities)
        sut.clear()
        assert list(sut) == []

    async def test_replace(self) -> None:
        sut = SingleTypeEntityCollection()
        entities = (DummyEntityOne(), DummyEntityOne(), DummyEntityOne())
        first = entities[0]
        others = entities[1:]
        sut.add(first)
        sut.replace(*others)
        assert list(sut) == list(others)

    def test___getitem____by_entity_id(self) -> None:
        sut = SingleTypeEntityCollection()
        entities = (DummyEntityOne(), DummyEntityOne(), DummyEntityOne())
        sut.add(*entities)
        assert sut[entities[0].id] is entities[0]
        assert sut[entities[1].id] is entities[1]
        assert sut[entities[2].id] is entities[2]

    def test___delitem___by_entity_id(self) -> None:
        sut = SingleTypeEntityCollection()
        entities = (DummyEntityOne(), DummyEntityOne(), DummyEntityOne())
        sut.add(*entities)

        del sut[entities[0].id]

        assert list(sut) == list(entities[1:])

    def test___contains____by_entity_id(self) -> None:
        sut = SingleTypeEntityCollection()
        entity = DummyEntityOne()
        sut.add(entity)

        assert entity.id in sut

    def test_freeze(self) -> None:
        sut = SingleTypeEntityCollection()
        entities = (DummyEntityOne(), DummyEntityOne(), DummyEntityOne())
        sut.add(*entities)
        sut.freeze()
        for entity in entities:
            assert entity.is_frozen
