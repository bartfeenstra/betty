__lazy_modules__ = {"betty.stores.memory", "collections.abc", "typing"}

from collections.abc import Iterator
from typing import Any

import pytest

from betty.stores.memory import MemoryStore, TransientMemoryStore
from betty.test.store import StoreTestMixin, TransientStoreTestMixin


@StoreTestMixin
class TestMemoryStore:
    @pytest.fixture
    async def sut(self) -> MemoryStore:
        return MemoryStore()

    @pytest.fixture(params=(True, None, 123, 123.456, [], {}))
    def value(self, request: pytest.FixtureRequest) -> Iterator[Any]:
        return request.param


@TransientStoreTestMixin
class TestTransientMemoryStore:
    @pytest.fixture
    async def sut(self) -> TransientMemoryStore:
        return TransientMemoryStore()

    @pytest.fixture(params=(True, None, 123, 123.456, [], {}))
    def value(self, request: pytest.FixtureRequest) -> Iterator[Any]:
        return request.param
