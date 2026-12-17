from __future__ import annotations

__lazy_modules__ = {
    "betty.entities.citation",
    "betty.entities.person",
    "betty.entities.person_name",
    "betty.entities.source",
    "betty.localizer",
    "pytest",
}

import pytest

from betty.entities.citation import Citation
from betty.entities.person import Person
from betty.entities.person_name import PersonName
from betty.entities.source import Source
from betty.localizer import default_localizer


class TestPersonName:
    def test___init___should_require_at_least_one_type_of_name(self) -> None:
        with pytest.raises(ValueError):  # noqa: PT011
            PersonName(person=Person())

    def test___init___with_citations(self) -> None:
        citation = Citation(source=Source())
        sut = PersonName(person=Person(), individual="Janet", citations=[citation])
        assert list(sut.citations) == [citation]

    def test_label(self) -> None:
        assert (
            default_localizer.localize(
                PersonName(
                    person=Person(), individual="Janet", affiliation="Not a Girl"
                ).label
            )
            == "Janet Not a Girl"
        )

    def test_person(self) -> None:
        person = Person()
        sut = PersonName(
            person=person,
            individual="Janet",
            affiliation="Not a Girl",
        )
        assert sut.person == person
        assert [sut] == list(person.names)

    def test_locale(self) -> None:
        person = Person()
        sut = PersonName(
            person=person,
            individual="Janet",
            affiliation="Not a Girl",
        )
        assert sut.locale is None

    def test_citations(self) -> None:
        person = Person()
        sut = PersonName(
            person=person,
            individual="Janet",
            affiliation="Not a Girl",
        )
        assert list(sut.citations) == []

    def test_individual(self) -> None:
        person = Person()
        individual = "Janet"
        sut = PersonName(
            person=person,
            individual=individual,
            affiliation="Not a Girl",
        )
        assert sut.individual == individual

    def test_affiliation(self) -> None:
        person = Person()
        affiliation = "Not a Girl"
        sut = PersonName(
            person=person,
            individual="Janet",
            affiliation=affiliation,
        )
        assert sut.affiliation == affiliation
