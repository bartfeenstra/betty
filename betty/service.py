"""
The service API.
"""

from __future__ import annotations

__lazy_modules__ = {"collections.abc"}

from abc import ABCMeta, abstractmethod
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Any, Final, Protocol, Self, final, override

from typing_extensions import disjoint_base

from betty.freezers.life_cycle import FrozenOnBootstrap
from betty.life_cycle.manage import ManagedLifeCycle
from betty.prop import HasProps, Prop

type ServiceFactory[OwnerT: ServiceContainer, FactoryServiceT] = Callable[
    [OwnerT], FactoryServiceT
]
type ServiceOrFactory[OwnerT: ServiceContainer, ServiceT, FactoryServiceT] = (
    Service[ServiceT] | ServiceFactory[OwnerT, FactoryServiceT]
)


@final
class ServiceLevelCallable[ServiceLevelT: ServiceLevel, **P, ReturnT](Protocol):
    """
    A callable that takes a service level as its first positional argument.
    """

    async def __call__(  # noqa: D102
        self, services: ServiceLevelT, /, *args: P.args, **kwargs: P.kwargs
    ) -> ReturnT:
        pass


@final
@dataclass(frozen=True)
class Service[ServiceT]:
    """
    Wrap a service so it can be type-checked as such.
    """

    service: ServiceT


class ServiceManager[
    OwnerT: ServiceContainer,
    ServiceT,
    GetServiceT,
    GetterServiceT,
    FactoryServiceT,
](Prop[OwnerT, GetServiceT]):
    """
    Manage a single service for a service provider.
    """

    def __init__(self, factory: ServiceOrFactory[OwnerT, ServiceT, FactoryServiceT], /):
        self.__service_or_factory = factory

    @override
    def pre_init_owner(self, owner: OwnerT, /) -> None:
        owner.assert_not_bootstrapped()
        setattr(
            owner,
            f"_service_{self.ownership.name}",
            self._new_service_getter(owner),
        )

    @abstractmethod
    def _new_service_getter(self, owner: OwnerT, /) -> GetterServiceT:
        """
        Create a new service getter.

        The getter is capable of lazily returning the service, creating a new one, returning a cache one, or returning
        a service override.

        The getter MUST be thread-safe.
        """

    @final
    @override
    def get(self, owner: OwnerT, /) -> GetServiceT:
        return self._get_service(getattr(owner, f"_service_{self.ownership.name}"))

    @abstractmethod
    def _get_service(self, service: GetterServiceT, /) -> GetServiceT:
        """
        Get the service from the getter.
        """

    @final
    def _get_service_or_factory(
        self, owner: OwnerT, /
    ) -> ServiceOrFactory[OwnerT, ServiceT, FactoryServiceT]:
        return getattr(
            owner,
            f"_service_{self.ownership.name}_or_factory",
            self.__service_or_factory,
        )

    @final
    def override(
        self,
        owner: OwnerT,
        service: ServiceOrFactory[OwnerT, ServiceT, FactoryServiceT],
        /,
    ) -> None:
        """
        Override the service for the given service provider.

        Calling this will prevent the existing factory from being called.

        This MUST only be called from ``instance.__init__()``.
        """
        owner.assert_not_bootstrapped()
        setattr(owner, f"_service_{self.ownership.name}_or_factory", service)


@disjoint_base
class ServiceContainer[ServiceLevelT: ServiceLevel](
    FrozenOnBootstrap, HasProps, ManagedLifeCycle, metaclass=ABCMeta
):
    """
    A service container.
    """

    @property
    @abstractmethod
    def level(self) -> ServiceLevelT:
        """
        The nearest available service level.
        """

    @property
    @abstractmethod
    def levels(self) -> Iterable[ServiceLevel]:
        """
        All available service levels, all the way upstream.
        """


@disjoint_base
class ServiceLevel(ServiceContainer):
    """
    A service level.
    """

    def __init__(self, *args: Any, upstream: ServiceLevel | None = None, **kwargs: Any):
        from betty.factory import Factory

        super().__init__(*args, **kwargs)
        self.__upstream = upstream
        self.factory: Final[Factory] = Factory(self)
        """
        The object factory.
        """

    @final
    @override
    @property
    def level(self) -> Self:
        return self

    @final
    @override
    @property
    def levels(self) -> Iterable[ServiceLevel]:
        yield self
        if self.__upstream:
            yield from self.__upstream.levels
