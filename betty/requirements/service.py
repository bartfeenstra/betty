"""
Service requirements.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Final, TypeIs, final

from betty.classtools.class_var.frozen import FrozenClassVar
from betty.functools.decor import Arg0Transformer
from betty.importlib import fully_qualified_name
from betty.requirement import UnmetRequirement
from betty.service import ServiceLevel

if TYPE_CHECKING:
    from collections.abc import Sequence

    from betty.localizer import AnyLocalizable
    from betty.service import ServiceContainer, ServiceManager
    from betty.user.location import Locator


@FrozenClassVar
def require_service_level[OwnerT: ServiceLevel](owner: type[OwnerT], /):
    """
    Get a requirement on a service level.
    """
    transformer = ServiceLevelTransformer(owner)
    return Arg0Transformer(transformer, transformer.is_arg)


@final
@dataclass(frozen=True, slots=True)
class ServiceLevelTransformer[ServiceLevelT: ServiceLevel]:
    """
    Transform the existing service level argument into the required service level.
    """

    services: type[ServiceLevelT]

    def __call__(self, services_: ServiceLevel, /) -> ServiceLevelT:
        """
        Transform the service level.
        """
        for services in services_.levels:
            if isinstance(services, self.services):
                return services
        raise UnmetRequirement(
            f"This requires a(n) {fully_qualified_name(self.services)}, but a(n) {fully_qualified_name(services)} was given."
        )

    def is_arg(self, arg: Any) -> TypeIs[ServiceLevel]:
        """
        Check that an argument is a service level.
        """
        return isinstance(arg, ServiceLevel)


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


@final
class ServiceManagerRequirementGetter:
    """
    Get a requirement on a service manager.
    """

    def __get__[OwnerT: ServiceManager](self, instance: OwnerT, owner: type[OwnerT]):
        return ServiceManagerRequirement(instance)


@final
class ServiceManagerRequirement[GetServiceT]:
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

    async def _check(self, services_: ServiceLevel, /) -> GetServiceT:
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
