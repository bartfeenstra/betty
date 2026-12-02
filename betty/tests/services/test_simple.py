from __future__ import annotations

__lazy_modules__ = {"betty.services.simple"}
from betty.service import ServiceContainer, ServiceLevel
from betty.services.simple import service


class _ServiceContainer(ServiceContainer):
    level = ServiceLevel()
    levels = (level,)


async def test_service__with_asynchronous_service() -> None:
    my_first_service = object()

    class _Owner(_ServiceContainer):
        @service
        async def my_first_service(self) -> object:
            return my_first_service

    owner = _Owner()
    async with owner:
        assert await owner.my_first_service is my_first_service


async def test_service__with_synchronous_service() -> None:
    my_first_service = object()

    class _Owner(_ServiceContainer):
        @service
        def my_first_service(self) -> object:
            return my_first_service

    owner = _Owner()
    async with owner:
        assert owner.my_first_service is my_first_service
