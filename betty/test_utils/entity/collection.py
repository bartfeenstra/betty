"""
Test utilities for :py:mod:`betty.entity.collection`.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.entity", "betty.test_utils"}

from typing import TYPE_CHECKING, Any

import pytest

from betty.entity import Entity
from betty.test_utils import AbstractMethod

if TYPE_CHECKING:
    from collections.abc import Sequence

    from betty.entity.collection import EntityCollection


class EntityCollectionTestBase[EntityT: Entity]:
    """
    A base class for testing :py:class:`betty.entity.collection.EntityCollection` implementations.
    """

    @pytest.fixture
    def sut(self) -> EntityCollection[EntityT]:
        """
        Provide the system(s) under test.
        """
        raise AbstractMethod

    @pytest.fixture
    async def sut_entities(self) -> Sequence[EntityT]:
        """
        Produce entities to test the collections with.

        This MUST return at least 3 entities.
        """
        raise AbstractMethod

    async def test_entity_collection_test_base_sut_entities(
        self, sut_entities: Sequence[EntityT]
    ) -> None:
        """
        Tests :py:meth:`betty.test_utils.entity.collection.EntityCollectionTestBase.sut_entities` implementations.
        """
        assert len(sut_entities) >= 3

    async def test_add(
        self, sut: EntityCollection[EntityT], sut_entities: Sequence[EntityT]
    ) -> None:
        """
        Tests :py:meth:`betty.entity.collection.EntityCollection.add` implementations.
        """
        sut.add(*sut_entities)
        assert list(sut) == list(sut_entities)

    async def test_add_with_duplicate_entities(
        self, sut: EntityCollection[EntityT], sut_entities: Sequence[EntityT]
    ) -> None:
        """
        Tests :py:meth:`betty.entity.collection.EntityCollection.add` implementations.
        """
        sut.add(sut_entities[0], sut_entities[1], sut_entities[0], sut_entities[2])
        assert list(sut) == list(sut_entities[0:3])

    async def test_remove(
        self, sut: EntityCollection[EntityT], sut_entities: Sequence[EntityT]
    ) -> None:
        """
        Tests :py:meth:`betty.entity.collection.EntityCollection.remove` implementations.
        """
        sut.add(*sut_entities)
        first = sut_entities[0]
        sut.add(*sut_entities)
        sut.remove(first)
        assert list(sut) == list(sut_entities[1:])
        sut.remove(*sut_entities)
        assert list(sut) == []

    async def test___delitem____by_entity(
        self, sut: EntityCollection[EntityT], sut_entities: Sequence[EntityT]
    ) -> None:
        """
        Tests :py:meth:`betty.entity.collection.EntityCollection.__delitem__` implementations.
        """
        sut.add(*sut_entities)
        first = sut_entities[0]
        sut.add(*sut_entities)
        del sut[first]
        assert list(sut) == list(sut_entities[1:])

    async def test___contains____by_entity(
        self, sut: EntityCollection[EntityT], sut_entities: Sequence[EntityT]
    ) -> None:
        """
        Tests :py:meth:`betty.entity.collection.EntityCollection.__contains__` implementations.
        """
        sut.add(sut_entities[0])
        assert sut_entities[0] in sut
        assert sut_entities[1] not in sut

    @pytest.mark.parametrize(
        "value",
        [
            True,
            False,
            [],
        ],
    )
    async def test___contains____by_unsupported_type(
        self, value: Any, sut: EntityCollection[EntityT]
    ) -> None:
        """
        Tests :py:meth:`betty.entity.collection.EntityCollection.__contains__` implementations.
        """
        assert value not in sut

    async def test___len__(
        self, sut: EntityCollection[EntityT], sut_entities: Sequence[EntityT]
    ) -> None:
        """
        Tests :py:meth:`betty.entity.collection.EntityCollection.__len__` implementations.
        """
        assert len(sut) == 0
        sut.add(*sut_entities)
        assert len(sut) == len(sut_entities)

    async def test___iter__(
        self, sut: EntityCollection[EntityT], sut_entities: Sequence[EntityT]
    ) -> None:
        """
        Tests :py:meth:`betty.entity.collection.EntityCollection.__iter__` implementations.
        """
        assert list(iter(sut)) == []
        sut.add(*sut_entities)
        assert list(iter(sut)) == list(sut_entities)

    async def test_clear(
        self, sut: EntityCollection[EntityT], sut_entities: Sequence[EntityT]
    ) -> None:
        """
        Tests :py:meth:`betty.entity.collection.EntityCollection.__iter__` implementations.
        """
        sut.add(*sut_entities)
        sut.clear()
        assert list(sut) == []

    async def test_replace(
        self, sut: EntityCollection[EntityT], sut_entities: Sequence[EntityT]
    ) -> None:
        """
        Tests :py:meth:`betty.entity.collection.EntityCollection.replace` implementations.
        """
        first = sut_entities[0]
        others = sut_entities[1:]
        sut.add(first)
        sut.replace(*others)
        assert list(sut) == list(others)
