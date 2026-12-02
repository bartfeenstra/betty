"""
Test utilities for :py:mod:`betty.service_provider`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, final, override

from betty.service_level import ServiceContainer, ServiceLevel

if TYPE_CHECKING:
    from collections.abc import Iterable


class DummyServiceContainer[ServiceLevelT: ServiceLevel](
    ServiceContainer[ServiceLevelT]
):
    """
    A dummy service container.
    """

    def __init__(self, *args: Any, level: ServiceLevelT, **kwargs: Any):
        super().__init__(*args, **kwargs)
        self._level = level
        self._levels = (level,)

    @final
    @override
    @property
    def level(self) -> ServiceLevelT:
        return self._level

    @final
    @override
    @property
    def levels(self) -> Iterable[ServiceLevel]:
        yield self._level
