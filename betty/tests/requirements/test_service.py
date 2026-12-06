__lazy_modules__ = {"betty.requirements.service", "betty.service", "unittest.mock"}

from unittest.mock import AsyncMock

import pytest

from betty.requirement import UnmetRequirement
from betty.requirements.service import (
    ServiceLevelRequirementGetter,
    UnmetServiceRequirement,
)
from betty.service import ServiceLevel, ServiceManager


class TestUnmetServiceRequirement:
    def test_service(self) -> None:
        service = AsyncMock(spec=ServiceManager)
        assert UnmetServiceRequirement(service, "Oops!").service is service


class _ServiceLevel(ServiceLevel):
    pass


class _DownstreamServiceLevel(ServiceLevel):
    pass


class TestServiceLevelRequirementGetter:
    def test_services(self) -> None:
        assert ServiceLevelRequirementGetter(_ServiceLevel).services is _ServiceLevel

    async def test___call____unmet(self) -> None:
        sut = ServiceLevelRequirementGetter(_ServiceLevel)
        with pytest.raises(UnmetRequirement):
            sut(ServiceLevel())

    async def test___call____met(self) -> None:
        sut = ServiceLevelRequirementGetter(_ServiceLevel)
        services = _ServiceLevel()
        assert sut(services) is services

    async def test___call____chained_unmet(self) -> None:
        sut = ServiceLevelRequirementGetter(_ServiceLevel)
        with pytest.raises(UnmetRequirement):
            sut(_DownstreamServiceLevel(upstream=ServiceLevel()))

    async def test___call____chained_met(self) -> None:
        sut = ServiceLevelRequirementGetter(_ServiceLevel)
        services = _ServiceLevel()
        assert sut(_DownstreamServiceLevel(upstream=services)) is services
