from __future__ import annotations

__lazy_modules__ = {"betty.entity.collection.pool", "betty.test.entity", "typing"}

from typing import Any

import pytest

from betty.associations.to_one import ToOne
from betty.entity import Entity, EntityDefinition
from betty.entity.collection.pool import EntityPool
from betty.freezers.attr import AttrFreezable
from betty.test.entity import DummyEntityOne
from betty.test.locale.localizable import dummy_countable_localizable


@EntityDefinition(
    "left",
    label="-",
    label_plural="-",
    label_countable=dummy_countable_localizable,
)
class _TestEntityPool_OneToOne_Left(AttrFreezable, Entity):
    one_right = ToOne["_TestEntityPool_OneToOne_Right"](
        "betty.tests.entity.collection.test_pool:_TestEntityPool_OneToOne_Right",
        "one_left",
        label="-",
    ).optional


@EntityDefinition(
    "right",
    label="-",
    label_plural="-",
    label_countable=dummy_countable_localizable,
)
class _TestEntityPool_OneToOne_Right(AttrFreezable, Entity):
    one_left = ToOne[_TestEntityPool_OneToOne_Left](
        "betty.tests.entity.collection.test_pool:_TestEntityPool_OneToOne_Left",
        "one_right",
        label="-",
    ).optional


class TestEntityPool:
    async def test_add(self) -> None:
        sut = EntityPool()
        entities = (
            _TestEntityPool_OneToOne_Left(),
            _TestEntityPool_OneToOne_Right(),
            DummyEntityOne(),
        )
        sut.add(*entities)
        assert list(sut) == list(entities)

    async def test_add_with_duplicate_entities(self) -> None:
        sut = EntityPool()
        entities = (
            _TestEntityPool_OneToOne_Left(),
            _TestEntityPool_OneToOne_Right(),
            DummyEntityOne(),
        )
        sut.add(entities[0], entities[1], entities[0], entities[2])
        assert list(sut) == list(entities[0:3])

    async def test_remove(self) -> None:
        sut = EntityPool()
        entities = (
            _TestEntityPool_OneToOne_Left(),
            _TestEntityPool_OneToOne_Right(),
            DummyEntityOne(),
        )
        sut.add(*entities)
        first = entities[0]
        sut.add(*entities)
        sut.remove(first)
        assert list(sut) == list(entities[1:])
        sut.remove(*entities)
        assert list(sut) == []

    async def test___delitem____by_entity(self) -> None:
        sut = EntityPool()
        entities = (
            _TestEntityPool_OneToOne_Left(),
            _TestEntityPool_OneToOne_Right(),
            DummyEntityOne(),
        )
        sut.add(*entities)
        first = entities[0]
        sut.add(*entities)
        del sut[first]
        assert list(sut) == list(entities[1:])

    async def test___contains____by_entity(self) -> None:
        sut = EntityPool()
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
        sut = EntityPool()
        assert value not in sut

    async def test___len__(self) -> None:
        sut = EntityPool()
        entities = (
            _TestEntityPool_OneToOne_Left(),
            _TestEntityPool_OneToOne_Right(),
            DummyEntityOne(),
        )
        assert len(sut) == 0
        sut.add(*entities)
        assert len(sut) == len(entities)

    async def test___iter__(self) -> None:
        sut = EntityPool()
        entities = (
            _TestEntityPool_OneToOne_Left(),
            _TestEntityPool_OneToOne_Right(),
            DummyEntityOne(),
        )
        assert list(iter(sut)) == []
        sut.add(*entities)
        assert list(iter(sut)) == list(entities)

    async def test_clear(self) -> None:
        sut = EntityPool()
        entities = (
            _TestEntityPool_OneToOne_Left(),
            _TestEntityPool_OneToOne_Right(),
            DummyEntityOne(),
        )
        sut.add(*entities)
        sut.clear()
        assert list(sut) == []

    async def test_replace(self) -> None:
        sut = EntityPool()
        entities = (
            _TestEntityPool_OneToOne_Left(),
            _TestEntityPool_OneToOne_Right(),
            DummyEntityOne(),
        )
        first = entities[0]
        others = entities[1:]
        sut.add(first)
        sut.replace(*others)
        assert list(sut) == list(others)

    def test___init___with_entities(self) -> None:
        entity = DummyEntityOne()
        sut = EntityPool(entity)
        assert entity in sut

    def test_add_(self) -> None:
        sut = EntityPool()
        left = _TestEntityPool_OneToOne_Left()
        right = _TestEntityPool_OneToOne_Right()
        left.one_right = right
        sut.add(left)
        assert left in sut
        assert right in sut

    def test_unchecked(self) -> None:
        sut = EntityPool()
        left = _TestEntityPool_OneToOne_Left()
        right = _TestEntityPool_OneToOne_Right()
        left.one_right = right
        with sut.unchecked():
            sut.add(left)
        assert left in sut
        assert right not in sut
