from __future__ import annotations

from betty.service_level import (
    DownstreamServiceLevel,
    HasServiceLevel,
    ServiceLevel,
    resolve_service_level,
)


class TestDownstreamServiceLevel:
    def test_upstream(self) -> None:
        upstream = ServiceLevel()
        sut = DownstreamServiceLevel(upstream=upstream)
        assert sut.upstream is upstream


class TestHasServiceLevel:
    def test___init__(self) -> None:
        class _Owner(HasServiceLevel):
            pass

        services = ServiceLevel()
        owner = _Owner(services=services)
        assert owner.services is services


def test_resolve_service_level__with_service_level() -> None:
    services = ServiceLevel()
    assert resolve_service_level(services) is services


def test_resolve_service_level__with_has_service_level() -> None:
    services = ServiceLevel()
    assert resolve_service_level(HasServiceLevel(services=services)) is services
