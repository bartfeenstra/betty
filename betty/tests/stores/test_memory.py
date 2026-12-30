__lazy_modules__ = {"betty.stores.memory"}

import pytest

from betty.stores.memory import MemoryStore, TransientMemoryStore
from betty.test.store import StoreTestMixin, TransientStoreTestMixin


@StoreTestMixin
class TestMemoryStore:
    @pytest.fixture
    async def sut(self) -> MemoryStore:
        return MemoryStore()


@TransientStoreTestMixin
class TestTransientMemoryStore:
    @pytest.fixture
    async def sut(self) -> TransientMemoryStore:
        return TransientMemoryStore()
