from __future__ import annotations

__lazy_modules__ = {"betty.entity.collection.multiple", "betty.test.entity", "typing"}

from typing import Any

import pytest

from betty.entity.collection.multiple import MultipleTypesEntityCollection
from betty.test.entity import (
    DummyEntityFour,
    DummyEntityOne,
    DummyEntityThree,
    DummyEntityTwo,
    DummyNonPublicFacingEntityOne,
)


class TestMultipleTypesEntityCollection:
    async def test_add(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        sut.add(*entities)
        assert list(sut) == list(entities)

    async def test_add_with_duplicate_entities(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        sut.add(entities[0], entities[1], entities[0], entities[2])
        assert list(sut) == list(entities[0:3])

    async def test_remove(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        sut.add(*entities)
        first = entities[0]
        sut.add(*entities)
        sut.remove(first)
        assert list(sut) == list(entities[1:])
        sut.remove(*entities)
        assert list(sut) == []

    async def test___delitem____by_entity(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        sut.add(*entities)
        first = entities[0]
        sut.add(*entities)
        del sut[first]
        assert list(sut) == list(entities[1:])

    async def test___contains____by_entity(self) -> None:
        sut = MultipleTypesEntityCollection()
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
        sut = MultipleTypesEntityCollection()
        assert value not in sut

    async def test___len__(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        assert len(sut) == 0
        sut.add(*entities)
        assert len(sut) == len(entities)

    async def test___iter__(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        assert list(iter(sut)) == []
        sut.add(*entities)
        assert list(iter(sut)) == list(entities)

    async def test_clear(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        sut.add(*entities)
        sut.clear()
        assert list(sut) == []

    async def test_replace(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        first = entities[0]
        others = entities[1:]
        sut.add(first)
        sut.replace(*others)
        assert list(sut) == list(others)

    def test___getitem____by_entity_type(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        sut.add(*entities)
        assert list(sut[DummyEntityOne]) == [
            entity for entity in entities if isinstance(entity, DummyEntityOne)
        ]

    def test___getitem____by_entity_type_id(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        sut.add(*entities)
        assert list(sut[DummyEntityOne.definition.id]) == [
            entity for entity in entities if isinstance(entity, DummyEntityOne)
        ]

    def test___delitem__(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        sut.add(*entities)

        del sut[entities[0]]

        assert list(sut) == list(entities[1:])

    def test_freeze(self) -> None:
        sut = MultipleTypesEntityCollection()
        entities = (
            DummyEntityOne(),
            DummyEntityTwo(),
            DummyEntityThree(),
            DummyEntityFour(),
            DummyNonPublicFacingEntityOne(),
        )
        sut.add(*entities)
        sut.freeze()
        for entity in entities:
            assert entity.is_frozen
            assert sut[entity.definition].is_frozen
