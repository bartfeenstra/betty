from __future__ import annotations

__lazy_modules__ = {"betty.services.simple"}
from betty.service import Service, ServiceContainer, ServiceLevel
from betty.services.simple import SynchronousServiceManager


class _ServiceContainer(ServiceContainer):
    level = ServiceLevel()
    levels = (level,)


class TestSynchronousServiceManager:
    async def test_get__with_service(self) -> None:
        my_first_service_value = object()

        class _Owner(_ServiceContainer):
            my_first_service = SynchronousServiceManager(
                Service(my_first_service_value)
            )

        owner = _Owner()
        async with owner:
            assert owner.my_first_service is my_first_service_value

    async def test_get__with_factory(self) -> None:
        my_first_service = object()

        class _Owner(_ServiceContainer):
            my_first_service = SynchronousServiceManager(lambda _: my_first_service)

        owner = _Owner()
        async with owner:
            assert owner.my_first_service is my_first_service
