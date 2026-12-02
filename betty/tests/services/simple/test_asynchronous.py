from __future__ import annotations

__lazy_modules__ = {"betty.life_cycle", "betty.services.simple"}

from betty.life_cycle import LifeCycle
from betty.service import Service, ServiceContainer, ServiceLevel
from betty.services.simple import AsynchronousServiceManager


class _ServiceContainer(ServiceContainer):
    level = ServiceLevel()
    levels = (level,)


class TestAsynchronousServiceManager:
    async def test_get__with_service(self) -> None:
        my_first_service_value = object()

        class _Owner(_ServiceContainer):
            my_first_service = AsynchronousServiceManager(
                Service(my_first_service_value)
            )

        owner = _Owner()
        async with owner:
            assert await owner.my_first_service is my_first_service_value

    async def test_get__with_factory(self) -> None:
        my_first_service_value = object()

        class _Owner(_ServiceContainer):
            my_first_service = AsynchronousServiceManager(
                lambda _: my_first_service_value
            )

        owner = _Owner()
        async with owner:
            assert await owner.my_first_service is my_first_service_value

    async def test_get__with_life_cycle(self) -> None:
        my_first_service_value = LifeCycle()

        class _Owner(_ServiceContainer):
            my_first_service = AsynchronousServiceManager(
                Service(my_first_service_value)
            )

        owner = _Owner()
        async with owner:
            actual = await owner.my_first_service
            assert actual is my_first_service_value
            assert actual.is_bootstrapped
