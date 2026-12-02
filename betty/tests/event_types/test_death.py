from __future__ import annotations

__lazy_modules__ = {
    "betty.date",
    "betty.entities.event",
    "betty.entities.person",
    "betty.entities.presence",
    "betty.event_types.birth",
    "betty.event_types.death",
    "betty.roles.subject",
}

from typing import TYPE_CHECKING

from betty.date import Date
from betty.entities.event import Event
from betty.entities.person import Person
from betty.entities.presence import Presence
from betty.event_types.birth import Birth
from betty.event_types.death import Death
from betty.roles.subject import Subject

if TYPE_CHECKING:
    from betty.project import Project


class TestDeath:
    async def test_may_create_may_not_for_person_without_presences(
        self, isolated_project: Project
    ) -> None:
        person = Person(id="my-first-person")

        assert await Death.should_exist(isolated_project, person) is False

    async def test_may_create_may_not_within_lifetime_threshold(
        self, isolated_project: Project
    ) -> None:
        person = Person(id="my-first-person")
        Presence(
            person,
            Subject(),
            Event(
                event_type=Birth(),
                date=Date(1970, 1, 1),
            ),
        )

        assert await Death.should_exist(isolated_project, person) is False

    async def test_may_create_may_over_lifetime_threshold(
        self, isolated_project: Project
    ) -> None:
        person = Person(id="my-first-person")
        Presence(
            person,
            Subject(),
            Event(
                event_type=Birth(),
                date=Date(1, 1, 1),
            ),
        )

        assert await Death.should_exist(isolated_project, person) is True
