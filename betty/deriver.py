"""
Provide an API to derive information from ancestries, and create new entities or update existing ones.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.date",
    "betty.entities.event",
    "betty.entities.person",
    "betty.entities.presence",
    "betty.event_type",
    "betty.localizables.gettext",
    "betty.roles.subject",
    "betty.user",
    "collections",
    "uuid",
}

from abc import ABCMeta, abstractmethod
from collections import defaultdict
from enum import Enum
from typing import TYPE_CHECKING, cast, final, override
from uuid import NAMESPACE_URL, uuid5

from betty.date import Date, DateRange
from betty.entities.event import Event
from betty.entities.person import Person
from betty.entities.presence import Presence
from betty.event_type import EventTypeDefinition, ShouldExistEventType
from betty.localizables.gettext import _
from betty.roles.subject import Subject
from betty.user import Severity

if TYPE_CHECKING:
    from collections.abc import Collection, Iterable, Mapping, Sequence, Set

    from betty.machine_name import MachineName
    from betty.project import Project


class Derivation(Enum):
    """
    Derivation types.
    """

    NONE = 1
    """
    No derivation took place.
    """

    CREATE = 2
    """
    The derivation created new data.
    """

    UPDATE = 3
    """
    The derivation updated existing data.
    """


def _derive_event_id(derivable_event_type: EventTypeDefinition, person: Person) -> str:
    return str(
        uuid5(
            NAMESPACE_URL,
            f"betty-deriver://{derivable_event_type.id}/{person.id}",
        )
    )


@final
class Deriver:
    """
    Derive information from ancestries, and create new entities or update existing ones.
    """

    def __init__(self, project: Project, /):
        self._project = project

    async def derive(self) -> None:
        """
        Derive additional data.
        """
        event_types = sorted(
            [
                event_type
                async for event_type in self._project.plugins[EventTypeDefinition]
            ],
            key=lambda event_type: event_type.id,
        )
        direct_predecessors = defaultdict(set)
        for event_type in event_types:
            for other_event_type in event_types:
                if event_type.before(other_event_type.id):
                    direct_predecessors[other_event_type.id].add(event_type.id)
                if event_type.after(other_event_type.id):
                    direct_predecessors[event_type.id].add(other_event_type.id)

        def _flatten_predecessors(event_type: MachineName) -> Iterable[MachineName]:
            for predecessor in direct_predecessors[event_type]:
                yield predecessor
                yield from _flatten_predecessors(predecessor)

        indirect_predecessors = {
            event_type.id: set(_flatten_predecessors(event_type.id))
            for event_type in event_types
        }
        after = defaultdict(set)
        before = defaultdict(set)
        for event_type in event_types:
            for other_event_type in event_types:
                if other_event_type.id in indirect_predecessors[event_type.id]:
                    after[event_type.id].add(other_event_type.id)
                    before[other_event_type.id].add(event_type.id)
                elif event_type.id in indirect_predecessors[other_event_type.id]:
                    after[other_event_type.id].add(event_type.id)
                    before[event_type.id].add(other_event_type.id)

        async for derivable_event_type in self._project.plugins[EventTypeDefinition]:
            created_derivations = 0
            updated_derivations = 0
            for person in self._project.ancestry[Person]:
                created, updated = await self._derive_person(
                    person, derivable_event_type, after, before
                )
                created_derivations += created
                updated_derivations += updated
            if updated_derivations > 0:
                await self._project.app.ui.message(
                    _(
                        "Updated {updated_derivations} {event_type} events based on existing information."
                    ).format(
                        updated_derivations=str(updated_derivations),
                        event_type=derivable_event_type.label,
                    ),
                    Severity.INFO,
                )
            if created_derivations > 0:
                await self._project.app.ui.message(
                    _(
                        "Created {created_derivations} additional {event_type} events based on existing information."
                    ).format(
                        created_derivations=str(created_derivations),
                        event_type=derivable_event_type.label,
                    ),
                    Severity.INFO,
                )

    async def _derive_person(
        self,
        person: Person,
        derivable_event_type: EventTypeDefinition,
        after: Mapping[MachineName, Set[MachineName]],
        before: Mapping[MachineName, Set[MachineName]],
    ) -> tuple[int, int]:
        # Gather any existing events that could be derived, or create a new derived event if needed.
        derivable_events: Sequence[tuple[Event, Derivation]] = [
            (event, Derivation.UPDATE)
            for event in _get_derivable_events(person, derivable_event_type)
        ]
        if not derivable_events:
            if list(
                filter(
                    lambda presence: (
                        presence.event.event_type.definition.id
                        == derivable_event_type.id
                    ),
                    person.presences,
                )
            ):
                return 0, 0
            if issubclass(
                derivable_event_type.cls,
                ShouldExistEventType,
            ) and await derivable_event_type.cls.should_exist(self._project, person):
                derivable_events = [
                    (
                        Event(
                            id=_derive_event_id(derivable_event_type, person),
                            event_type=await self._project.factory.new(
                                derivable_event_type.cls
                            ),
                        ),
                        Derivation.CREATE,
                    ),
                ]
            else:
                return 0, 0

        created_derivations = 0
        updated_derivations = 0

        for derivable_event, derivation in derivable_events:
            dates_derived = False
            # We know _get_derivable_events() only returns events without a date or a with a date range, but Python
            # does not let us express that in a(n intersection) type, so we must instead cast here.
            derivable_date = cast(DateRange | None, derivable_event.date)

            if derivable_date is None or derivable_date.end is None:
                dates_derived = dates_derived or _ComesBeforeDateDeriver.derive(
                    person, derivable_event, before[derivable_event_type.id]
                )

            if derivable_date is None or derivable_date.start is None:
                dates_derived = dates_derived or _ComesAfterDateDeriver.derive(
                    person, derivable_event, after[derivable_event_type.id]
                )

            if dates_derived:
                self._project.ancestry.add(derivable_event)
                if derivation is Derivation.CREATE:
                    created_derivations += 1
                    presence = Presence(person, Subject(), derivable_event)
                    self._project.ancestry.add(presence)
                else:
                    updated_derivations += 1

        return created_derivations, updated_derivations


class _DateDeriver(metaclass=ABCMeta):
    @classmethod
    def derive(
        cls,
        person: Person,
        derivable_event: Event,
        reference_event_types: Collection[MachineName],
    ) -> bool:
        if not reference_event_types:
            return False
        if not derivable_event.event_type:
            return False

        reference_events = _get_reference_events(
            person, reference_event_types, derivable_event.event_type.definition
        )
        reference_events_dates: Iterable[tuple[Event, Date]] = filter(
            lambda x: x[1].comparable, cls._get_events_dates(reference_events)
        )
        if derivable_event.date is not None:
            reference_events_dates = filter(
                lambda x: cls._compare(cast(DateRange, derivable_event.date), x[1]),
                reference_events_dates,
            )
        sorted_reference_events_dates = cls._sort(reference_events_dates)
        try:
            reference_event, reference_date = sorted_reference_events_dates[0]
        except IndexError:
            return False

        derivable_date = derivable_event.date
        if derivable_date is None:
            derivable_date = DateRange()
        derivable_event.date = cls._derive(
            derivable_date,
            Date(
                reference_date.year,
                reference_date.month,
                reference_date.day,
                fuzzy=reference_date.fuzzy,
            ),
        )
        derivable_event.citations.add(*reference_event.citations)

        return True

    @classmethod
    def _get_events_dates(cls, events: Iterable[Event]) -> Iterable[tuple[Event, Date]]:
        for event in events:
            if isinstance(event.date, Date):
                yield event, event.date
            if isinstance(event.date, DateRange):
                for date in cls._get_date_range_dates(event.date):
                    yield event, date

    @classmethod
    @abstractmethod
    def _get_date_range_dates(cls, date: DateRange) -> Iterable[Date]:
        pass

    @classmethod
    @abstractmethod
    def _compare(cls, derivable_date: DateRange, reference_date: Date) -> bool:
        pass

    @classmethod
    @abstractmethod
    def _sort(
        cls, events_dates: Iterable[tuple[Event, Date]]
    ) -> Sequence[tuple[Event, Date]]:
        pass

    @classmethod
    @abstractmethod
    def _derive(cls, derivable_date: DateRange, derived_date: Date) -> DateRange:
        pass


@final
class _ComesBeforeDateDeriver(_DateDeriver):
    @override
    @classmethod
    def _get_date_range_dates(cls, date: DateRange) -> Iterable[Date]:
        if date.start is not None and not date.start_is_boundary:
            yield date.start
        if date.end is not None:
            yield date.end

    @override
    @classmethod
    def _compare(cls, derivable_date: DateRange, reference_date: Date) -> bool:
        return derivable_date < reference_date

    @override
    @classmethod
    def _sort(
        cls, events_dates: Iterable[tuple[Event, Date]]
    ) -> Sequence[tuple[Event, Date]]:
        return sorted(events_dates, key=lambda x: x[1])

    @override
    @classmethod
    def _derive(cls, derivable_date: DateRange, derived_date: Date) -> DateRange:
        return DateRange(
            derivable_date.start,
            derived_date,
            start_is_boundary=derivable_date.start_is_boundary,
            end_is_boundary=True,
        )


@final
class _ComesAfterDateDeriver(_DateDeriver):
    @override
    @classmethod
    def _get_date_range_dates(cls, date: DateRange) -> Iterable[Date]:
        if date.start is not None:
            yield date.start
        if date.end is not None and not date.end_is_boundary:
            yield date.end

    @override
    @classmethod
    def _compare(cls, derivable_date: DateRange, reference_date: Date) -> bool:
        return derivable_date > reference_date

    @override
    @classmethod
    def _sort(
        cls, events_dates: Iterable[tuple[Event, Date]]
    ) -> Sequence[tuple[Event, Date]]:
        return sorted(events_dates, key=lambda x: x[1], reverse=True)

    @override
    @classmethod
    def _derive(cls, derivable_date: DateRange, derived_date: Date) -> DateRange:
        return DateRange(
            derived_date,
            derivable_date.end,
            start_is_boundary=True,
            end_is_boundary=derivable_date.end_is_boundary,
        )


def _get_derivable_events(
    person: Person, derivable_event_type: EventTypeDefinition
) -> Iterable[Event]:
    for presence in person.presences:
        event = presence.event

        # Ignore events of the wrong type.
        if not event.event_type:
            continue
        if event.event_type.definition.id != derivable_event_type.id:
            continue

        # Ignore events with enough date information that nothing more can be derived.
        if isinstance(event.date, Date):
            continue
        if (
            isinstance(event.date, DateRange)
            and event.date.start is not None
            and event.date.end is not None
        ):
            continue

        yield event


def _get_reference_events(
    person: Person,
    reference_event_types: Collection[MachineName],
    derivable_event_type: EventTypeDefinition,
) -> Iterable[Event]:
    for presence in person.presences:
        reference_event = presence.event

        if not reference_event.event_type:
            continue
        if reference_event.event_type.definition.id not in reference_event_types:
            continue

        if not reference_event.date:
            continue
        if isinstance(reference_event.date, DateRange):
            if derivable_event_type.before(reference_event.event_type.definition.id):
                reference_date = reference_event.date.start
            else:
                reference_date = reference_event.date.end
            if reference_date is None:
                continue
            if reference_date.fuzzy:
                continue

        yield reference_event
