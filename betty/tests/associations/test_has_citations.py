from __future__ import annotations

__lazy_modules__ = {
    "betty.entities.citation",
    "betty.entities.source",
    "betty.test_utils.associations.has_citations",
}

from betty.entities.citation import Citation
from betty.entities.source import Source
from betty.test_utils.associations.has_citations import DummyHasCitations


class TestHasCitations:
    def test_citations(self) -> None:
        citation = Citation(source=Source())
        sut = DummyHasCitations(citations=[citation])
        assert list(sut.citations) == [citation]
