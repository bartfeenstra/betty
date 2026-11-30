from __future__ import annotations

import pytest

from betty.requirement import UnmetRequirement
from betty.requirements.service_level import (
    RequirableServiceLevel,
    ServiceLevelTransformer,
)
from betty.service_level import DownstreamServiceLevel, ServiceLevel


class _ServiceLevel(ServiceLevel):
    pass


class _DownstreamServiceLevel(DownstreamServiceLevel):
    pass


class TestServiceLevelTransformer:
    def test_services(self) -> None:
        assert ServiceLevelTransformer(_ServiceLevel).services is _ServiceLevel

    async def test___call____unmet(self) -> None:
        sut = ServiceLevelTransformer(_ServiceLevel)
        with pytest.raises(UnmetRequirement):
            sut(ServiceLevel())

    async def test___call____met(self) -> None:
        sut = ServiceLevelTransformer(_ServiceLevel)
        services = _ServiceLevel()
        assert sut(services) is services

    async def test___call____chained_unmet(self) -> None:
        sut = ServiceLevelTransformer(_ServiceLevel)
        with pytest.raises(UnmetRequirement):
            sut(_DownstreamServiceLevel(upstream=ServiceLevel()))

    async def test___call____chained_met(self) -> None:
        sut = ServiceLevelTransformer(_ServiceLevel)
        services = _ServiceLevel()
        assert sut(_DownstreamServiceLevel(upstream=services)) is services

    def test_is_arg(self) -> None:
        sut = ServiceLevelTransformer(_ServiceLevel)
        assert sut.is_arg(ServiceLevel())
        assert not sut.is_arg(object())


class TestRequirableServiceLevel:
    def test_require(self) -> None:
        class _RequirableServiceLevel(RequirableServiceLevel):
            pass

        services = _RequirableServiceLevel()
        assert _RequirableServiceLevel.require(services) is services
        with pytest.raises(UnmetRequirement):
            _RequirableServiceLevel.require(ServiceLevel())
