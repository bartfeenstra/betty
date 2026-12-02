from __future__ import annotations

__lazy_modules__ = {
    "betty.date",
    "betty.enrichers.deriver",
    "betty.entities.event",
    "betty.entities.person",
    "betty.entities.presence",
    "betty.event_types.birth",
    "betty.event_types.death",
    "betty.event_types.residence",
    "betty.load",
    "betty.project",
    "betty.roles.subject",
    "betty.test_utils.entity",
}

from typing import TYPE_CHECKING

from betty.date import Date, DateRange
from betty.enrichers.deriver import Deriver
from betty.entities.event import Event
from betty.entities.person import Person
from betty.entities.presence import Presence
from betty.event_types.birth import Birth
from betty.event_types.death import Death
from betty.event_types.residence import Residence
from betty.load import load
from betty.project import Project
from betty.roles.subject import Subject
from betty.test_utils.entity import record_added

if TYPE_CHECKING:
    from betty.test_utils.conftest import NewIsolatedProject


class TestDeriver:
    async def test_enrich(self, new_isolated_project: NewIsolatedProject) -> None:
        person = Person(id="my-first-person")
        event = Event(
            event_type=Residence(),
            date=Date(1, 1, 1),
        )
        Presence(person, Subject(), event)

        async with new_isolated_project() as project:
            project.ancestry.add(person)
            Project.enrichers.add_init_plugins(project, Deriver)
            async with project:
                with record_added(project.ancestry) as added:
                    await load(project)

                assert len(person.presences) == 3
                birth = next(
                    presence
                    for presence in person.presences
                    if presence.event.event_type
                    and presence.event.event_type.definition.id == Birth.definition.id
                )
                assert birth is not None
                assert birth.event is not None
                assert isinstance(birth.event, Event)
                assert (
                    DateRange(None, Date(1, 1, 1), end_is_boundary=True)
                    == birth.event.date
                )
                end = next(
                    presence
                    for presence in person.presences
                    if presence.event.event_type
                    and presence.event.event_type.definition.id == Death.definition.id
                )
                assert end is not None
                assert end.event is not None
                assert (
                    DateRange(Date(1, 1, 1), start_is_boundary=True) == end.event.date
                )
                assert len(added[Event]) == 2
                assert birth.event in added[Event]
                assert end.event in added[Event]
