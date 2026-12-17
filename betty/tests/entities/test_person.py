from __future__ import annotations

__lazy_modules__ = {
    "betty.associations.to_one",
    "betty.entities.event",
    "betty.entities.person",
    "betty.entities.person_name",
    "betty.entities.presence",
    "betty.event_types.birth",
    "betty.genders.non_binary",
    "betty.localizer",
    "betty.privacy",
    "betty.roles.subject",
    "pytest",
}

import pytest

from betty.associations.to_one import MissingAssociate, Placeholder
from betty.entities.event import Event
from betty.entities.person import Person
from betty.entities.person_name import PersonName
from betty.entities.presence import Presence
from betty.event_types.birth import Birth
from betty.genders.non_binary import NonBinary
from betty.localizer import default_localizer
from betty.privacy import Privacy
from betty.roles.subject import Subject


class TestPerson:
    def test___init____with_children(self) -> None:
        child = Person()
        sut = Person(children=[child])
        assert list(sut.children) == [child]
        assert [sut] == list(child.parents)

    def test___init____with_parents(self) -> None:
        parent = Person()
        sut = Person(parents=[parent])
        assert list(sut.parents) == [parent]
        assert [sut] == list(parent.children)

    def test___init____with_presences(self) -> None:
        event = Event(event_type=Birth())
        presence = Presence(Placeholder, Subject(), event)
        sut = Person(presences=[presence])
        assert list(sut.presences) == [presence]
        assert sut == presence.person

    def test___init____with_names(self) -> None:
        name = PersonName(
            person=Placeholder,
            individual="Janet",
            affiliation="Not a Girl",
        )
        sut = Person(names=[name])
        assert list(sut.names) == [name]
        assert sut == name.person

    def test_label__minimal(self) -> None:
        assert default_localizer.localize(Person().label)

    def test_label__without_public_names(self) -> None:
        label = default_localizer.localize(
            Person(
                names=[
                    PersonName(
                        person=Placeholder, individual="Janet", privacy=Privacy.PRIVATE
                    )
                ]
            ).label
        )
        assert label
        assert "Janet" not in label

    def test_label__with_public_name(self) -> None:
        assert (
            default_localizer.localize(
                Person(
                    names=[
                        PersonName(
                            person=Placeholder,
                            individual="Janet",
                            affiliation="Not a Girl",
                        )
                    ]
                ).label
            )
        ) == "Janet Not a Girl"

    def test_parents(self) -> None:
        sut = Person()
        parent = Person()
        sut.parents.add(parent)
        assert list(sut.parents) == [parent]
        assert [sut] == list(parent.children)
        sut.parents.remove(parent)
        assert list(sut.parents) == []
        assert list(parent.children) == []

    def test_children(self) -> None:
        sut = Person()
        child = Person()
        sut.children.add(child)
        assert list(sut.children) == [child]
        assert [sut] == list(child.parents)
        sut.children.remove(child)
        assert list(sut.children) == []
        assert list(child.parents) == []

    def test_presences(self) -> None:
        event = Event(event_type=Birth())
        sut = Person()
        presence = Presence(sut, Subject(), event)
        sut.presences.add(presence)
        assert list(sut.presences) == [presence]
        assert sut == presence.person
        sut.presences.remove(presence)
        assert list(sut.presences) == []
        with pytest.raises(MissingAssociate):
            presence.person  # noqa: B018

    def test_names(self) -> None:
        sut = Person()
        name = PersonName(
            person=sut,
            individual="Janet",
            affiliation="Not a Girl",
        )
        assert list(sut.names) == [name]
        assert sut == name.person
        sut.names.remove(name)
        assert list(sut.names) == []
        with pytest.raises(MissingAssociate):
            name.person  # noqa: B018

    def test_id(self) -> None:
        sut = Person(id="my-first-person")
        assert sut.id == "my-first-person"

    def test_file_references(self) -> None:
        sut = Person()
        assert list(sut.files) == []

    def test_citations(self) -> None:
        sut = Person()
        assert list(sut.citations) == []

    def test_links(self) -> None:
        sut = Person()
        assert list(sut.links) == []

    def test_private(self) -> None:
        sut = Person()
        assert sut.privacy is Privacy.UNDETERMINED

    def test_siblings__without_parents(self) -> None:
        sut = Person(id="person")
        assert list(sut.siblings) == []

    def test_siblings__with_one_common_parent(self) -> None:
        sut = Person()
        sibling = Person()
        parent = Person()
        parent.children = [sut, sibling]
        assert list(sut.siblings) == [sibling]

    def test_siblings__with_multiple_common_parents(self) -> None:
        sut = Person()
        sibling = Person()
        parent = Person()
        parent.children = [sut, sibling]
        assert list(sut.siblings) == [sibling]

    def test_ancestors__without_parents(self) -> None:
        sut = Person(id="person")
        assert list(sut.ancestors) == []

    def test_ancestors__with_parent(self) -> None:
        sut = Person()
        parent = Person()
        sut.parents.add(parent)
        grandparent = Person()
        parent.parents.add(grandparent)
        assert list(sut.ancestors) == [parent, grandparent]

    def test_descendants__without_parents(self) -> None:
        sut = Person(id="person")
        assert list(sut.descendants) == []

    def test_descendants__with_parent(self) -> None:
        sut = Person()
        child = Person()
        sut.children.add(child)
        grandchild = Person()
        child.children.add(grandchild)
        assert list(sut.descendants) == [child, grandchild]

    def test_gender(self) -> None:
        gender = NonBinary()
        sut = Person()
        sut.gender = gender
        assert sut.gender is gender
