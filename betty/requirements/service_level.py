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

from typing import final

from betty.service import ServiceLevel


@final
class _ServiceLevelRequirementGetter:
    def __get__[ServiceLevelT: ServiceLevel](
        self, instance: None, owner: type[ServiceLevelT]
    ):
        # @todo
        raise NotImplementedError


def require_service_level(services: ServiceLevel, /):
    """
    Transform the service level.
    """
    # @todo
    raise NotImplementedError
    # for services in services_.levels:
    #     if isinstance(services, self.services):
    #         return services
    # raise UnmetRequirement(
    #     f"This requires a(n) {fully_qualified_name(self.services)}, but a(n) {fully_qualified_name(services)} was given."
    # )
