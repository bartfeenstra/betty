"""
Service requirements.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Final, TypeIs, final

from betty.classtools.class_var.frozen import FrozenClassVar
from betty.functools.decor import Arg0Transformer, Arg1Inserter
from betty.importlib import fully_qualified_name
from betty.requirement import UnmetRequirement
from betty.service import ServiceLevel

if TYPE_CHECKING:
    from collections.abc import Sequence

    from betty.localizer import AnyLocalizable
    from betty.service import ServiceContainer, ServiceManager
    from betty.user.location import Locator


def _is_service_level(arg: Any, /) -> TypeIs[ServiceLevel]:
    return isinstance(arg, ServiceLevel)


@FrozenClassVar
def require_service_level[OwnerT: ServiceLevel](
    owner: type[OwnerT], /
) -> Arg0Transformer[ServiceLevel, OwnerT]:
    """
    Get a requirement on a service level.
    """
    return Arg0Transformer(ServiceLevelTransformer(owner), _is_service_level)


@final
@dataclass(frozen=True, slots=True)
class ServiceLevelTransformer[ServiceLevelT: ServiceLevel]:
    """
    Transform the existing service level argument into the required service level.
    """

    services: type[ServiceLevelT]

    def __call__(self, services_: ServiceLevel, /) -> ServiceLevelT:
        """
        Get the service level.
        """
        for services in services_.levels:
            if isinstance(services, self.services):
                return services
        raise UnmetRequirement(
            f"This requires a(n) {fully_qualified_name(self.services)}, but a(n) {fully_qualified_name(services)} was given."
        )


class UnmetServiceRequirement(UnmetRequirement):
    """
    Raised when a requirement on a service is not met.
    """

    def __init__(
        self,
        service: ServiceManager,
        message: AnyLocalizable,
        *,
        locators: Sequence[Locator] = (),
    ):
        super().__init__(message, locators=locators)
        self.service: Final[ServiceManager] = service
        """
        The service for which the error was raised.
        """


@property
def require_service[OwnerT: ServiceManager](
    owner: OwnerT, /
) -> Arg1Inserter[ServiceLevel, OwnerT]:
    """
    Get a requirement on a service manager.
    """
    return Arg1Inserter(ServiceManagerTransformer(owner), _is_service_level)


@final
class ServiceManagerTransformer[GetServiceT]:
    """
    Check that a service is available.
    """

    def __init__(
        self,
        service: ServiceManager[ServiceContainer, Any, GetServiceT, Any, Any],
        /,
    ):
        super().__init__()
        self.service: Final[
            ServiceManager[ServiceContainer, Any, GetServiceT, Any, Any]
        ] = service
        """
        The required service manager.
        """

    async def __call__(self, services_: ServiceLevel, /) -> GetServiceT:
        """
        Get the service.
        """
        ownership = self.service.ownership
        for services in services_.levels:
            if isinstance(services, ownership.owner):
                service = getattr(type(services), ownership.name, None)
                if service and isinstance(service, type(self.service)):
                    return service
        raise UnmetServiceRequirement(
            self.service,
            f"Cannot locate the {self.service.ownership.name} service on any available service level.",
        )
