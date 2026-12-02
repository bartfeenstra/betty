from __future__ import annotations

__lazy_modules__ = {"betty.service"}

from betty.service import ServiceLevel


class TestServiceContainer:
    pass


class TestServiceLevel:
    def test_level(self) -> None:
        sut = ServiceLevel()
        assert sut.level is sut

    def test_levels__without_upstream(self) -> None:
        sut = ServiceLevel()
        assert list(sut.levels) == [sut]

    def test_levels__with_upstream(self) -> None:
        upstream = ServiceLevel()
        sut = ServiceLevel(upstream=upstream)
        assert list(sut.levels) == [sut, upstream]

    def test_levels__with_upstreams(self) -> None:
        upstream_upstream = ServiceLevel()
        upstream = ServiceLevel(upstream=upstream_upstream)
        sut = ServiceLevel(upstream=upstream)
        assert list(sut.levels) == [sut, upstream, upstream_upstream]
