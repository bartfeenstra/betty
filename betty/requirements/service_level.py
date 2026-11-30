"""
Service level requirements.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Final, TypeIs, final

from betty.functools.decor import Arg0Transformer
from betty.importlib import fully_qualified_name
from betty.requirement import UnmetRequirement
from betty.service_level import DownstreamServiceLevel, ServiceLevel


@final
class _ServiceLevelRequirementGetter:
    def __get__[ServiceLevelT: ServiceLevel](
        self, instance: None, owner: type[ServiceLevelT]
    ):
        transformer = ServiceLevelTransformer(owner)
        return Arg0Transformer(transformer, transformer.is_arg)


@final
@dataclass(frozen=True, slots=True)
class ServiceLevelTransformer[ServiceLevelT: ServiceLevel]:
    """
    Transform the existing service level argument into the required service level.
    """

    services: type[ServiceLevelT]

    def __call__(self, services: ServiceLevel, /) -> ServiceLevelT:
        """
        Transform the service level.
        """
        if isinstance(services, self.services):
            return services
        if isinstance(services, DownstreamServiceLevel):
            return self(services.upstream)
        raise UnmetRequirement(
            f"This requires a(n) {fully_qualified_name(self.services)}, but a(n) {fully_qualified_name(services)} was given."
        )

    def is_arg(self, arg: Any) -> TypeIs[ServiceLevel]:
        """
        Check that an argument is a service level.
        """
        return isinstance(arg, ServiceLevel)


class RequirableServiceLevel(ServiceLevel):
    """
    A service level that can be required.
    """

    require: Final[_ServiceLevelRequirementGetter] = _ServiceLevelRequirementGetter()
