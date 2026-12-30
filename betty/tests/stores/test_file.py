__lazy_modules__ = {"betty.stores.file", "collections.abc", "pathlib", "typing"}

from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

from betty.classtools.mixin import mixin
from betty.stores.file import (
    BinaryFileStore,
    PickledFileStore,
    TransientBinaryFileStore,
    TransientPickledFileStore,
)
from betty.test.store import StoreTestMixin, TransientStoreTestMixin


@StoreTestMixin
class TestPickledFileStore:
    @pytest.fixture
    async def sut(self, tmp_path: Path) -> PickledFileStore:
        return PickledFileStore(tmp_path)

    @pytest.fixture(params=(True, None, 123, 123.456, [], {}))
    def value(self, request: pytest.FixtureRequest) -> Any:
        return request.param


@TransientStoreTestMixin
class TestTransientPickledFileStore:
    @pytest.fixture
    async def sut(self, tmp_path: Path) -> TransientPickledFileStore:
        return TransientPickledFileStore(tmp_path)

    @pytest.fixture(params=(True, None, 123, 123.456, [], {}))
    def value(self, request: pytest.FixtureRequest) -> Any:
        return request.param


@mixin
class _BinaryFileStoreTestMixin:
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


@StoreTestMixin
@_BinaryFileStoreTestMixin
class TestBinaryFileStore:
    @pytest.fixture
    async def sut(self, tmp_path: Path) -> BinaryFileStore:
        return BinaryFileStore(tmp_path)

    @pytest.fixture
    def value(self) -> bytes:
        return b"SomeBytes"


@TransientStoreTestMixin
@_BinaryFileStoreTestMixin
class TestTransientBinaryFileStore:
    @pytest.fixture
    async def sut(self, tmp_path: Path) -> TransientBinaryFileStore:
        return TransientBinaryFileStore(tmp_path)

    @pytest.fixture
    def value(self) -> bytes:
        return b"SomeBytes"
