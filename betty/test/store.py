"""
Test utilities for :py:mod:`betty.store`.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.store", "betty.test"}

from typing import TYPE_CHECKING, Any, final

import pytest

from betty.classtools.mixin import mixin
from betty.store import Store, StoreItem, TransientStore
from betty.test import AbstractMethod

if TYPE_CHECKING:
    from collections.abc import Iterator


@final
@mixin
class StoreTestMixin:
    """
    A mixin for tests of :py:class:`betty.store.Store` implementations.
    """

    @pytest.fixture
    def sut(self) -> Store:
        """
        The store under test.
        """
        raise AbstractMethod

    @pytest.fixture(params=(True, None, 123, 123.456, [], {}))
    def value(self, request: pytest.FixtureRequest) -> Iterator[Any]:
        """
        The value to store.
        """
        return request.param

    async def test_with_scope[T](self, sut: Store[T], value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.Store.with_scope`.
        """
        sut_with_scope_one = sut.with_scope("scopey")
        sut_with_scope_two = sut.with_scope("scopey")
        assert sut_with_scope_one is not sut
        assert sut_with_scope_two is not sut
        key = "hello-world"
        await sut_with_scope_one.set(key, value)
        item = await sut_with_scope_two.get(key)
        assert item
        assert await item.value() == value

    async def test_has__without_hit[T](self, sut: Store[T], value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.Store.has`.
        """
        assert not await sut.get("id")

    async def test_has__with_hit[T](self, sut: Store[T], value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.Store.has`.
        """
        await sut.set("id", value)
        assert await sut.has("id")

    async def test_hasset__without_hit[T](self, sut: Store[T], value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.Store.hasset`.
        """
        async with sut.hasset("id") as result:
            assert result is not None
            await result(value)
        item = await sut.get("id")
        assert item is not None
        assert await item.value() == value

    async def test_hasset__with_hit[T](self, sut: Store[T], value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.Store.hasset`.
        """
        await sut.set("id", value)
        async with sut.hasset("id") as result:
            assert result is None

    async def test_get__without_hit[T](self, sut: Store[T], value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.Store.get`.
        """
        item = await sut.get("id")
        assert item is None

    async def test_set__and_get[T](self, sut: Store[T], value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.Store.get` and :py:meth:`betty.store.Store.set`.
        """
        await sut.set("id", value)
        item = await sut.get("id")
        assert item is not None
        assert await item.value() == value

    async def test_set__and_get_with_modified[T](self, sut: Store[T], value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.Store.get` and :py:meth:`betty.store.Store.set`.
        """
        modified = 123456789
        await sut.set("id", value, modified=modified)
        item = await sut.get("id")
        assert item is not None
        assert item.modified == modified

    async def test_getset__without_hit[T](self, sut: Store[T], value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.Store.getset`.
        """
        async with sut.getset("id") as result:
            assert not isinstance(result, StoreItem)
            await result(value)
        item = await sut.get("id")
        assert item is not None
        assert await item.value() == value

    async def test_getset__with_hit[T](self, sut: Store[T], value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.Store.getset`.
        """
        await sut.set("id", value)
        async with sut.getset("id") as result:
            assert isinstance(result, StoreItem)
            assert await result.value() == value


@final
@mixin
@StoreTestMixin
class TransientStoreTestMixin:
    """
    A mixin for tests of :py:class:`betty.store.TransientStore` implementations.
    """

    async def test_clear[T](self, sut: TransientStore[T], value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.TransientStore.clear`.
        """
        await sut.set("id", value)
        await sut.clear()
        assert await sut.get("id") is None

    async def test_delete[T](self, sut: TransientStore, value: T) -> None:
        """
        Test implementations of :py:meth:`betty.store.TransientStore.delete`.
        """
        await sut.set("id", value)
        await sut.delete("id")
        assert await sut.get("id") is None
