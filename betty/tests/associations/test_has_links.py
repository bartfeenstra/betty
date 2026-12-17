from __future__ import annotations

__lazy_modules__ = {"betty.entities.link", "betty.test.associations.has_links"}

from betty.entities.link import Link
from betty.test.associations.has_links import DummyHasLinks


class TestHasLinks:
    def test_links(self) -> None:
        link = Link("https://example.com")
        sut = DummyHasLinks(links=[link])
        assert list(sut.links) == [link]
