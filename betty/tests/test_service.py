from __future__ import annotations

__lazy_modules__ = {"betty.functools", "betty.life_cycle", "betty.typing", "pytest"}

from collections.abc import Callable
from typing import override

import pytest

from betty.functools import LazyReCallable
from betty.life_cycle import AlreadyBootstrapped
from betty.service import Service, ServiceContainer, ServiceLevel, ServiceManager
from betty.typing import Unreachable


class _ServiceContainer(ServiceContainer):
    level = ServiceLevel()
    levels = (level,)


class _DummyServiceManager[OwnerT: _ServiceContainer](
    ServiceManager[OwnerT, object, object, Callable[[], object], object]
):
    @override
    def _new_service_getter(self, owner: OwnerT, /) -> Callable[[], object]:
        def _factory() -> object:
            factory = self._get_service_or_factory(owner)
            if isinstance(factory, Service):
                return factory.service
            return factory(owner)

        return LazyReCallable(_factory)

    @override
    def _get_service(self, service: Callable[[], object], /) -> object:
        return service()


class TestServiceManager:
    def test_get(self) -> None:
        service = object()

        class _Owner(_ServiceContainer):
            @_DummyServiceManager
            def my_first_service(self) -> object:
                return service

        assert _Owner.my_first_service.get(_Owner()) is service

    async def test_pre_init_owner__initialized_already(self) -> None:
        class _Owner(_ServiceContainer):
            @_DummyServiceManager
            def my_first_service(self) -> object:
                raise Unreachable

        owner = _Owner()
        async with owner:
            with pytest.raises(AlreadyBootstrapped):
                _Owner.my_first_service.pre_init_owner(owner)

    async def test_override(self) -> None:
        class _Owner(_ServiceContainer):
            def __init__(self, my_first_service: object, /):
                super().__init__()
                type(self).my_first_service.override(self, Service(my_first_service))

            @_DummyServiceManager
            def my_first_service(self) -> object:
                raise Unreachable

        service = object()
        owner = _Owner(service)
        async with owner:
            assert owner.my_first_service is service

    async def test_override__initialized_already(self) -> None:
        class _Owner(_ServiceContainer):
            @_DummyServiceManager
            def my_first_service(self) -> object:
                raise Unreachable

        owner = _Owner()
        async with owner:
            with pytest.raises(AlreadyBootstrapped):
                _Owner.my_first_service.override(owner, Service(object()))


class TestServiceContainer:
    pass


class TestServiceLevel:
    def test_level(self) -> None:
        sut = ServiceLevel()
        assert sut.level is sut

    def test_levels__without_upstream(self) -> None:
        sut = ServiceLevel()
        assert list(sut.levels) == [sut]

    def test_levels__with_upstream(self) -> None:
        upstream = ServiceLevel()
        sut = ServiceLevel(upstream=upstream)
        assert list(sut.levels) == [sut, upstream]

    def test_levels__with_upstreams(self) -> None:
        upstream_upstream = ServiceLevel()
        upstream = ServiceLevel(upstream=upstream_upstream)
        sut = ServiceLevel(upstream=upstream)
        assert list(sut.levels) == [sut, upstream, upstream_upstream]
