"""
Service levels.
"""

from __future__ import annotations

from typing import Any, Final

from typing_extensions import disjoint_base

from betty.classtools.init import Init
from betty.freezers.life_cycle import FrozenOnBootstrap
from betty.life_cycle.manage import ManagedLifeCycle


@disjoint_base
class ServiceLevel(FrozenOnBootstrap, Init, ManagedLifeCycle):
    """
    A service level.
    """


class DownstreamServiceLevel[UpstreamT: ServiceLevel = ServiceLevel](ServiceLevel):
    """
    A service level that has another upstream service level.
    """

    def __init__(
        self,
        *args: Any,
        upstream: UpstreamT,
        **kwargs: Any,
    ):
        super().__init__(*args, **kwargs)
        self.upstream: Final[UpstreamT] = upstream
        """
        The upstream service level.
        """


@disjoint_base
class HasServiceLevel[ServiceLevelT: ServiceLevel = ServiceLevel]:
    """
    An object that exposes a service level.
    """

    def __init__(self, *args: Any, services: ServiceLevelT, **kwargs: Any):
        self.services: Final[ServiceLevelT] = services
        super().__init__(*args, **kwargs)


type ResolvableServiceLevel[ServiceLevelT: ServiceLevel = ServiceLevel] = (
    ServiceLevelT | HasServiceLevel[ServiceLevelT]
)


def resolve_service_level[ServiceLevelT: ServiceLevel = ServiceLevel](
    services: ResolvableServiceLevel[ServiceLevelT], /
) -> ServiceLevelT:
    """
    Resolve a value to a service level.
    """
    if isinstance(services, ServiceLevel):
        return services
    return services.services
