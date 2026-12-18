__lazy_modules__ = {"betty.stores.file", "collections.abc", "pathlib", "tempfile"}

from collections.abc import AsyncGenerator, Iterator, Sequence
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, override

import pytest

from betty.stores.file import (
    BinaryFileStore,
    PickledFileStore,
    TransientBinaryFileStore,
    TransientPickledFileStore,
)
from betty.test.store import StoreTestBase, _scopes


class _TestPickledFileStore(StoreTestBase[Any]):
    @override
    def _values(self) -> Iterator[Any]:
        yield True
        yield None
        yield 123
        yield 123.456
        yield []
        yield {}


class TestPickledFileStore(_TestPickledFileStore):
    @override
    @asynccontextmanager
    async def _new_sut(
        self, *, scopes: Sequence[str] = ()
    ) -> AsyncGenerator[PickledFileStore[Any]]:
        with TemporaryDirectory() as cache_directory:
            yield PickledFileStore(cache_directory, scopes=scopes)


class TestTransientPickledFileStore(_TestPickledFileStore, StoreTestBase[Any]):
    @override
    @asynccontextmanager
    async def _new_sut(
        self, *, scopes: Sequence[str] = ()
    ) -> AsyncGenerator[TransientPickledFileStore[Any]]:
        with TemporaryDirectory() as cache_directory:
            yield TransientPickledFileStore(cache_directory, scopes=scopes)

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


class _TestBinaryFileStore(StoreTestBase[bytes]):
    @override
    def _values(self) -> Iterator[bytes]:
        yield b"SomeBytes"

    @pytest.mark.parametrize(
        "scopes",
        [
            (),
            ("scopey", "dopey"),
        ],
    )
    def test_directory(self, scopes: Sequence[str], tmp_path: Path) -> None:
        sut = TransientBinaryFileStore(tmp_path, scopes=scopes)
        assert sut.directory == tmp_path.joinpath(*scopes)

    @pytest.mark.parametrize(
        ("expected_path_components", "scopes"),
        [
            (("b80bb7740288fda1f201890375a60c8f",), ()),
            (
                (
                    "scopey",
                    "dopey",
                    "b80bb7740288fda1f201890375a60c8f",
                ),
                (
                    "scopey",
                    "dopey",
                ),
            ),
        ],
    )
    def test_file(
        self,
        expected_path_components: Sequence[str],
        scopes: Sequence[str],
        tmp_path: Path,
    ) -> None:
        sut = TransientBinaryFileStore(tmp_path, scopes=scopes)
        assert sut.file("id") == tmp_path.joinpath(*expected_path_components)


class TestBinaryFileStore(_TestBinaryFileStore):
    @override
    @asynccontextmanager
    async def _new_sut(
        self, *, scopes: Sequence[str] = ()
    ) -> AsyncGenerator[BinaryFileStore]:
        with TemporaryDirectory() as cache_directory:
            yield BinaryFileStore(cache_directory, scopes=scopes)


class TestTransientBinaryFileStore(_TestBinaryFileStore, StoreTestBase[bytes]):
    @override
    @asynccontextmanager
    async def _new_sut(
        self, *, scopes: Sequence[str] = ()
    ) -> AsyncGenerator[TransientBinaryFileStore]:
        with TemporaryDirectory() as cache_directory:
            yield TransientBinaryFileStore(cache_directory, scopes=scopes)

    @_scopes()
    async def test_clear(self, scopes: Sequence[str]) -> None:
        async with self._new_sut(scopes=scopes) as sut:
            await sut.set("id", next(self._values()))
            await sut.clear()
            assert await sut.get("id") is None

    @_scopes()
    async def test_delete(self, scopes: Sequence[str]) -> None:
        async with self._new_sut(scopes=scopes) as sut:
            await sut.set("id", next(self._values()))
            await sut.delete("id")
            assert await sut.get("id") is None
