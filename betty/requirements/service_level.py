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
