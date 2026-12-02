from __future__ import annotations

__lazy_modules__ = {"betty.requirement", "betty.requirements.service_level", "pytest"}

import pytest

from betty.requirement import UnmetRequirement
from betty.requirements.service_level import (
    ServiceLevelTransformer,
)
from betty.service import ServiceLevel


class _ServiceLevel(ServiceLevel):
    pass


class _DownstreamServiceLevel(ServiceLevel):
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
