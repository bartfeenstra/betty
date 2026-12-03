"""
Service level requirements.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.importlib",
    "betty.requirement",
    "betty.service",
    "dataclasses",
    "wrapt",
}

from dataclasses import dataclass
from typing import Any, final

from wrapt import FunctionWrapper, decorator

from betty.importlib import fully_qualified_name
from betty.requirement import UnmetRequirement
from betty.service import ServiceLevel


@final
class RequirementWrapper(FunctionWrapper[Any, Any]):
    """
    A decorator proxy that can also check requirements directly.
    """


@final
class _ServiceLevelRequirementGetter:
    def __get__[ServiceLevelT: ServiceLevel](
        self, instance: None, owner: type[ServiceLevelT]
    ):
        return ServiceLevelTransformer(owner)


@final
@dataclass(frozen=True, slots=True)
class ServiceLevelTransformer[ServiceLevelT: ServiceLevel]:
    """
    Transform the existing service level argument into the required service level.
    """

    services: type[ServiceLevelT]

    @decorator(proxy=RequirementWrapper)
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
