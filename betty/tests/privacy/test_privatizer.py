from __future__ import annotations

__lazy_modules__ = {
    "betty.date",
    "betty.entities.citation",
    "betty.entities.file",
    "betty.entities.file_reference",
    "betty.entities.person",
    "betty.entities.presence",
    "betty.entities.source",
    "betty.event_types.birth",
    "betty.event_types.death",
    "betty.event_types.marriage",
    "betty.privacy.privatizer",
    "betty.project",
    "betty.roles.subject",
    "betty.test_utils.user.ui",
    "datetime",
}

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest

from betty.date import Date, DateRange
from betty.entities.citation import Citation
from betty.entities.enclosure import Enclosure
from betty.entities.event import Event
from betty.entities.file import File
from betty.entities.file_reference import FileReference
from betty.entities.person import Person
from betty.entities.place import Place
from betty.entities.presence import Presence
from betty.entities.source import Source
from betty.event_types.birth import Birth
from betty.event_types.death import Death
from betty.event_types.marriage import Marriage
from betty.privacy import Privacy
from betty.privacy.privatizer import Privatizer
from betty.project import Project
from betty.roles.subject import Subject
from betty.test_utils.user.ui import StaticUi

if TYPE_CHECKING:
    from collections.abc import Sequence


def _expand_person(generation: int) -> Sequence[tuple[bool, Privacy, Event | None]]:
    multiplier = abs(generation) + 1 if generation < 0 else 1
    lifetime_threshold_year = (
        datetime.now(tz=UTC).year - Project.default_lifetime_threshold * multiplier
    )
    date_under_lifetime_threshold = Date(lifetime_threshold_year + 1, 1, 1)
    date_range_start_under_lifetime_threshold = DateRange(date_under_lifetime_threshold)
    date_range_end_under_lifetime_threshold = DateRange(
        None, date_under_lifetime_threshold
    )
    date_over_lifetime_threshold = Date(lifetime_threshold_year - 1, 1, 1)
    date_range_start_over_lifetime_threshold = DateRange(date_over_lifetime_threshold)
    date_range_end_over_lifetime_threshold = DateRange(
        None, date_over_lifetime_threshold
    )
    return [
        # If there are no events for a person, they are private.
        (True, Privacy.UNDETERMINED, None),
        (True, Privacy.PRIVATE, None),
        (False, Privacy.PUBLIC, None),
        # Deaths and other end-of-life events are special, but only for the person whose privacy is being checked:
        # - If they're present without dates, the person isn't private.
        # - If they're present and their dates or date ranges' end dates are in the past, the person isn't private.
        (
            generation != 0,
            Privacy.UNDETERMINED,
            Event(
                event_type=Death(),
                date=Date(
                    datetime.now(tz=UTC).year,
                    datetime.now(tz=UTC).month,
                    datetime.now(tz=UTC).day,
                ),
            ),
        ),
        (
            generation != 0,
            Privacy.UNDETERMINED,
            Event(
                event_type=Death(),
                date=date_under_lifetime_threshold,
            ),
        ),
        (
            True,
            Privacy.UNDETERMINED,
            Event(
                event_type=Death(),
                date=date_range_start_under_lifetime_threshold,
            ),
        ),
        (
            generation != 0,
            Privacy.UNDETERMINED,
            Event(
                event_type=Death(),
                date=date_range_end_under_lifetime_threshold,
            ),
        ),
        (
            False,
            Privacy.UNDETERMINED,
            Event(
                event_type=Death(),
                date=date_over_lifetime_threshold,
            ),
        ),
        (
            True,
            Privacy.UNDETERMINED,
            Event(
                event_type=Death(),
                date=date_range_start_over_lifetime_threshold,
            ),
        ),
        (
            False,
            Privacy.UNDETERMINED,
            Event(
                event_type=Death(),
                date=date_range_end_over_lifetime_threshold,
            ),
        ),
        (True, Privacy.PRIVATE, Event(event_type=Death())),
        (False, Privacy.PUBLIC, Event(event_type=Death())),
        (generation != 0, Privacy.UNDETERMINED, Event(event_type=Death())),
        # Regular events without dates do not affect privacy.
        (True, Privacy.UNDETERMINED, Event(event_type=Birth())),
        (True, Privacy.PRIVATE, Event(event_type=Birth())),
        (False, Privacy.PUBLIC, Event(event_type=Birth())),
        # Regular events with incomplete dates do not affect privacy.
        (
            True,
            Privacy.UNDETERMINED,
            Event(
                event_type=Birth(),
                date=Date(),
            ),
        ),
        (
            True,
            Privacy.PRIVATE,
            Event(
                event_type=Birth(),
                date=Date(),
            ),
        ),
        (
            False,
            Privacy.PUBLIC,
            Event(
                event_type=Birth(),
                date=Date(),
            ),
        ),
        # Regular events under the lifetime threshold do not affect privacy.
        (
            True,
            Privacy.UNDETERMINED,
            Event(
                event_type=Birth(),
                date=date_under_lifetime_threshold,
            ),
        ),
        (
            True,
            Privacy.PRIVATE,
            Event(
                event_type=Birth(),
                date=date_under_lifetime_threshold,
            ),
        ),
        (
            False,
            Privacy.PUBLIC,
            Event(
                event_type=Birth(),
                date=date_under_lifetime_threshold,
            ),
        ),
        (
            True,
            Privacy.UNDETERMINED,
            Event(
                event_type=Birth(),
                date=date_range_start_under_lifetime_threshold,
            ),
        ),
        (
            True,
            Privacy.PRIVATE,
            Event(
                event_type=Birth(),
                date=date_range_start_under_lifetime_threshold,
            ),
        ),
        (
            False,
            Privacy.PUBLIC,
            Event(
                event_type=Birth(),
                date=date_range_start_under_lifetime_threshold,
            ),
        ),
        (
            True,
            Privacy.UNDETERMINED,
            Event(
                event_type=Birth(),
                date=date_range_end_under_lifetime_threshold,
            ),
        ),
        (
            True,
            Privacy.PRIVATE,
            Event(
                event_type=Birth(),
                date=date_range_end_under_lifetime_threshold,
            ),
        ),
        (
            False,
            Privacy.PUBLIC,
            Event(
                event_type=Birth(),
                date=date_range_end_under_lifetime_threshold,
            ),
        ),
        # Regular events over the lifetime threshold affect privacy.
        (
            False,
            Privacy.UNDETERMINED,
            Event(
                event_type=Birth(),
                date=date_over_lifetime_threshold,
            ),
        ),
        (
            True,
            Privacy.PRIVATE,
            Event(
                event_type=Birth(),
                date=date_over_lifetime_threshold,
            ),
        ),
        (
            False,
            Privacy.PUBLIC,
            Event(
                event_type=Birth(),
                date=date_over_lifetime_threshold,
            ),
        ),
        (
            True,
            Privacy.UNDETERMINED,
            Event(
                event_type=Birth(),
                date=date_range_start_over_lifetime_threshold,
            ),
        ),
        (
            True,
            Privacy.PRIVATE,
            Event(
                event_type=Birth(),
                date=date_range_start_over_lifetime_threshold,
            ),
        ),
        (
            False,
            Privacy.PUBLIC,
            Event(
                event_type=Birth(),
                date=date_range_start_over_lifetime_threshold,
            ),
        ),
        (
            False,
            Privacy.UNDETERMINED,
            Event(
                event_type=Birth(),
                date=date_range_end_over_lifetime_threshold,
            ),
        ),
        (
            True,
            Privacy.PRIVATE,
            Event(
                event_type=Birth(),
                date=date_range_end_over_lifetime_threshold,
            ),
        ),
        (
            False,
            Privacy.PUBLIC,
            Event(
                event_type=Birth(),
                date=date_range_end_over_lifetime_threshold,
            ),
        ),
    ]


class TestPrivatizer:
    async def test_privatize__person_should_not_privatize_if_public(self) -> None:
        citation = Citation(source=Source())
        file = File(__file__)
        person = Person(privacy=Privacy.PUBLIC)
        person.citations.add(citation)
        FileReference(person, file)
        presence_as_subject = Presence(person, Subject(), Event(event_type=Birth()))
        presence_as_unknown = Presence(person, None, Event(event_type=Marriage()))
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            person
        )
        assert person.public
        assert citation.privacy is Privacy.UNDETERMINED
        assert file.privacy is Privacy.UNDETERMINED
        assert presence_as_subject.privacy is Privacy.UNDETERMINED
        assert presence_as_unknown.privacy is Privacy.UNDETERMINED

    async def test_privatize__person_should_privatize_if_private(self) -> None:
        citation = Citation(source=Source())
        file = File(__file__)
        person = Person(privacy=Privacy.PRIVATE)
        person.citations.add(citation)
        FileReference(person, file)
        presence_as_subject = Presence(person, Subject(), Event(event_type=Birth()))
        presence_as_unknown = Presence(person, None, Event(event_type=Marriage()))
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            person
        )
        assert person.private
        assert citation.private
        assert file.private
        assert presence_as_subject.private
        assert presence_as_unknown.private

    @pytest.mark.parametrize(("expected", "privacy", "event"), _expand_person(0))
    async def test_privatize__person_without_relatives(
        self,
        expected: bool,
        privacy: Privacy,
        event: Event | None,
    ) -> None:
        person = Person(privacy=privacy)
        if event is not None:
            Presence(person, Subject(), event)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            person
        )
        assert expected == person.private

    @pytest.mark.parametrize(("expected", "privacy", "event"), _expand_person(1))
    async def test_privatize__person_with_child(
        self,
        expected: bool,
        privacy: Privacy,
        event: Event | None,
    ) -> None:
        person = Person(privacy=privacy)
        child = Person()
        if event is not None:
            Presence(child, Subject(), event)
        person.children.add(child)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            person
        )
        assert expected == person.private

    @pytest.mark.parametrize(("expected", "privacy", "event"), _expand_person(2))
    async def test_privatize__person_with_grandchild(
        self,
        expected: bool,
        privacy: Privacy,
        event: Event | None,
    ) -> None:
        person = Person(privacy=privacy)
        child = Person()
        person.children.add(child)
        grandchild = Person()
        if event is not None:
            Presence(grandchild, Subject(), event)
        child.children.add(grandchild)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            person
        )
        assert expected == person.private

    @pytest.mark.parametrize(("expected", "privacy", "event"), _expand_person(3))
    async def test_privatize__person_with_great_grandchild(
        self,
        expected: bool,
        privacy: Privacy,
        event: Event | None,
    ) -> None:
        person = Person(privacy=privacy)
        child = Person()
        person.children.add(child)
        grandchild = Person()
        child.children.add(grandchild)
        great_grandchild = Person()
        if event is not None:
            Presence(great_grandchild, Subject(), event)
        grandchild.children.add(great_grandchild)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            person
        )
        assert expected == person.private

    @pytest.mark.parametrize(("expected", "privacy", "event"), _expand_person(-1))
    async def test_privatize__person_with_parent(
        self,
        expected: bool,
        privacy: Privacy,
        event: Event | None,
    ) -> None:
        person = Person(privacy=privacy)
        parent = Person()
        if event is not None:
            Presence(parent, Subject(), event)
        person.parents.add(parent)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            person
        )
        assert expected == person.private

    @pytest.mark.parametrize(("expected", "privacy", "event"), _expand_person(-2))
    async def test_privatize__person_with_grandparent(
        self,
        expected: bool,
        privacy: Privacy,
        event: Event | None,
    ) -> None:
        person = Person(privacy=privacy)
        parent = Person()
        person.parents.add(parent)
        grandparent = Person()
        if event is not None:
            Presence(grandparent, Subject(), event)
        parent.parents.add(grandparent)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            person
        )
        assert expected == person.private

    @pytest.mark.parametrize(("expected", "privacy", "event"), _expand_person(-3))
    async def test_privatize__person_with_great_grandparent(
        self,
        expected: bool,
        privacy: Privacy,
        event: Event | None,
    ) -> None:
        person = Person(privacy=privacy)
        parent = Person()
        person.parents.add(parent)
        grandparent = Person()
        parent.parents.add(grandparent)
        great_grandparent = Person()
        if event is not None:
            Presence(great_grandparent, Subject(), event)
        grandparent.parents.add(great_grandparent)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            person
        )
        assert expected == person.private

    async def test_privatize__event_should_not_privatize_if_public(self) -> None:
        citation = Citation(source=Source())
        event_file = File(__file__)
        event = Event(
            event_type=Birth(),
            privacy=Privacy.PUBLIC,
        )
        event.citations.add(citation)
        FileReference(event, event_file)
        person = Person()
        presence = Presence(person, Subject(), event)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            event
        )
        assert not event.private
        assert event_file.privacy is Privacy.UNDETERMINED
        assert citation.privacy is Privacy.UNDETERMINED
        assert presence.privacy is Privacy.UNDETERMINED

    async def test_privatize__event_should_privatize_if_private(self) -> None:
        citation = Citation(source=Source())
        file = File(__file__)
        event = Event(
            event_type=Birth(),
            privacy=Privacy.PRIVATE,
        )
        event.citations.add(citation)
        FileReference(event, file)
        person = Person()
        presence = Presence(person, Subject(), event)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            event
        )
        assert event.private
        assert presence.private
        assert file.private
        assert citation.private

    async def test_privatize__source_should_not_privatize_if_public(self) -> None:
        file = File(__file__)
        source = Source(
            name="The Source",
            privacy=Privacy.PUBLIC,
        )
        FileReference(source, file)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            source
        )
        assert not source.private
        assert file.privacy is Privacy.UNDETERMINED

    async def test_privatize__source_should_privatize_if_private(self) -> None:
        file = File(__file__)
        source = Source(
            name="The Source",
            privacy=Privacy.PRIVATE,
        )
        FileReference(source, file)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            source
        )
        assert source.private
        assert file.private

    async def test_privatize__citation_should_not_privatize_if_public(self) -> None:
        file = File(__file__)
        citation = Citation(
            source=Source(),
            privacy=Privacy.PUBLIC,
        )
        FileReference(citation, file)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            citation
        )
        assert citation.public
        assert file.privacy is Privacy.UNDETERMINED

    async def test_privatize__citation_should_privatize_if_private(self) -> None:
        file = File(__file__)
        citation = Citation(
            source=Source(),
            privacy=Privacy.PRIVATE,
        )
        FileReference(citation, file)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            citation
        )
        assert citation.private
        assert file.private

    async def test_privatize__file_should_not_privatize_if_public(self) -> None:
        citation = Citation(source=Source())
        file = File(__file__, privacy=Privacy.PUBLIC)
        file.citations.add(citation)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            file
        )
        assert file.public
        assert citation.privacy is Privacy.UNDETERMINED

    async def test_privatize__file_should_privatize_if_private(self) -> None:
        citation = Citation(source=Source())
        file = File(__file__, privacy=Privacy.PRIVATE)
        file.citations.add(citation)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            file
        )
        assert file.private
        assert citation.private

    @pytest.mark.parametrize(
        ("expected", "privacy", "events", "enclosures"),
        [
            (Privacy.PUBLIC, Privacy.PUBLIC, [], []),
            (Privacy.PRIVATE, Privacy.PRIVATE, [], []),
            (Privacy.PRIVATE, Privacy.UNDETERMINED, [], []),
            (
                Privacy.UNDETERMINED,
                Privacy.UNDETERMINED,
                [
                    Event(privacy=Privacy.PUBLIC),
                    Event(privacy=Privacy.PRIVATE),
                ],
                [],
            ),
            (
                Privacy.PRIVATE,
                Privacy.UNDETERMINED,
                [Event(privacy=Privacy.PRIVATE)],
                [],
            ),
            (
                Privacy.UNDETERMINED,
                Privacy.UNDETERMINED,
                [],
                [
                    Enclosure(
                        enclosed_by=Place(privacy=Privacy.PUBLIC), encloses=Place()
                    ),
                ],
            ),
        ],
    )
    async def test_privatize__place_should_determine_privacy(
        self,
        expected: Privacy,
        privacy: Privacy,
        events: Sequence[Event],
        enclosures: Sequence[Enclosure],
    ) -> None:
        place = Place(
            privacy=privacy,
            events=events,
            encloses=enclosures,
        )
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            place
        )
        assert place.privacy is expected

    async def test_privatize__place_should_not_privatize_public_enclosed_by(
        self,
    ) -> None:
        enclosed_by = Place(privacy=Privacy.PUBLIC)
        place = Place(
            privacy=Privacy.PRIVATE,
            enclosed_by=[Enclosure(enclosed_by=enclosed_by, encloses=Place())],
        )
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            place
        )
        assert enclosed_by.privacy is Privacy.PUBLIC

    async def test_privatize__place_should_not_privatize_enclosed_by_with_public_associations(
        self,
    ) -> None:
        enclosed_by = Place(
            encloses=[Enclosure(encloses=Place(), enclosed_by=Place())],
        )
        place = Place(
            privacy=Privacy.PRIVATE,
            enclosed_by=[Enclosure(enclosed_by=enclosed_by, encloses=Place())],
        )
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            place
        )
        assert enclosed_by.privacy is not Privacy.PRIVATE

    async def test_privatize__place_should_privatize_encloses(self) -> None:
        encloses = Place()
        place = Place(privacy=Privacy.PRIVATE)
        Enclosure(encloses=encloses, enclosed_by=place)
        await Privatizer(Project.default_lifetime_threshold, ui=StaticUi()).privatize(
            place
        )
        assert encloses.private
