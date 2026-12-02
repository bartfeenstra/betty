"""
Synchronous simple services.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.functools"}

from collections.abc import Callable
from typing import final, override

from betty.functools import LazyReCallable
from betty.service import (
    Service,
    ServiceContainer,
    ServiceFactory,
    ServiceManager,
    ServiceOrFactory,
)

type SynchronousServiceFactory[OwnerT: ServiceContainer, ServiceT] = ServiceFactory[
    OwnerT, ServiceT
]
type SynchronousServiceOrFactory[
    OwnerT: ServiceContainer,
    ServiceT,
] = ServiceOrFactory[OwnerT, ServiceT, ServiceT]
type TypedSynchronousServiceOrFactory[
    OwnerT: ServiceContainer,
    ServiceT,
] = ServiceT | SynchronousServiceOrFactory[OwnerT, ServiceT]


@final
class SynchronousServiceManager[OwnerT: ServiceContainer, ServiceT](
    ServiceManager[OwnerT, ServiceT, ServiceT, Callable[[], ServiceT], ServiceT]
):
    """
    Manage a synchronous service.
    """

    @override
    def _new_service_getter(self, owner: OwnerT, /) -> Callable[[], ServiceT]:
        def _factory() -> ServiceT:
            factory = self._get_service_or_factory(owner)
            if isinstance(factory, Service):
                return factory.service
            return factory(owner)

        return LazyReCallable(_factory)

    @override
    def _get_service(self, service: Callable[[], ServiceT], /) -> ServiceT:
        return service()
