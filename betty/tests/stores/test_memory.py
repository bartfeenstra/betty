__lazy_modules__ = {"betty.stores.memory", "collections.abc"}

from collections.abc import AsyncGenerator, Iterator, Sequence
from contextlib import asynccontextmanager
from typing import Any, override

from betty.stores.memory import MemoryStore, TransientMemoryStore
from betty.test.store import StoreTestBase, _scopes


class _TestMemoryStore(StoreTestBase[Any]):
    @override
    def _values(self) -> Iterator[Any]:
        yield True
        yield None
        yield 123
        yield 123.456
        yield []
        yield {}


class TestMemoryStore(_TestMemoryStore):
    @override
    @asynccontextmanager
    async def _new_sut(
        self, *, scopes: Sequence[str] = ()
    ) -> AsyncGenerator[MemoryStore[Any]]:
        yield MemoryStore(scopes=scopes)


class TestTransientMemoryStore(_TestMemoryStore, StoreTestBase[Any]):
    @override
    @asynccontextmanager
    async def _new_sut(
        self, *, scopes: Sequence[str] = ()
    ) -> AsyncGenerator[TransientMemoryStore[Any]]:
        yield TransientMemoryStore(scopes=scopes)

    @_scopes()
    async def test_clear(self, scopes: Sequence[str]) -> None:
        """
        Test implementations of :py:meth:`betty.store.TransientStore.clear`.
        """
        async with self._new_sut(scopes=scopes) as sut:
            await sut.set("id", next(self._values()))
            await sut.clear()
            assert await sut.get("id") is None

    @_scopes()
    async def test_delete(self, scopes: Sequence[str]) -> None:
        """
        Test implementations of :py:meth:`betty.store.TransientStore.delete`.
        """
        async with self._new_sut(scopes=scopes) as sut:
            await sut.set("id", next(self._values()))
            await sut.delete("id")
            assert await sut.get("id") is None
