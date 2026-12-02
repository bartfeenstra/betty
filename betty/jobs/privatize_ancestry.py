"""
Jobs to privatize ancestries.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.attrs.privacy",
    "betty.entities.person",
    "betty.localizables.gettext",
    "betty.localizables.markup",
    "betty.user",
    "collections",
}

from collections import defaultdict
from typing import TYPE_CHECKING, Final, final, override

from betty.attrs.privacy import HasPrivacy
from betty.entities.person import Person
from betty.job import Job
from betty.localizables.gettext import _, ngettext
from betty.localizables.markup import Quote
from betty.user import Severity

if TYPE_CHECKING:
    from collections.abc import Iterable, MutableMapping, MutableSequence

    from ty_extensions import Intersection

    from betty.entity import Entity
    from betty.job.scheduler import Scheduler
    from betty.machine_name import MachineName
    from betty.project import Project


@final
class PrivatizeAncestry(Job):
    """
    Privatize an ancestry.
    """

    id_for: Final[str] = "privatizer:privatize"
    """
    The job ID.
    """

    def __init__(self, /, *, dependencies: Iterable[str] = (), project: Project):
        super().__init__(self.id_for, dependencies=dependencies)
        self._project = project

    @override
    async def do(self, scheduler: Scheduler, /) -> None:
        ui = self._project.app.ui
        newly_privatized: MutableMapping[MachineName, int] = defaultdict(lambda: 0)
        entities: MutableSequence[Intersection[HasPrivacy, Entity]] = []
        for entity in self._project.ancestry:
            if isinstance(entity, HasPrivacy):
                entities.append(entity)
                if entity.private:
                    newly_privatized[entity.definition.id] -= 1

        for entity in entities:
            await self._project.privatizer.privatize(entity)

        for entity in entities:
            if entity.private:
                newly_privatized[entity.definition.id] += 1

        if newly_privatized[Person.definition.id] > 0:
            await ui.message(
                _(
                    "Privatized {count} people because they are likely still alive."
                ).format(
                    count=str(newly_privatized[Person.definition.id]),
                ),
                Severity.INFO,
            )
        for entity_type_id in set(newly_privatized) - {Person.definition.id}:
            if newly_privatized[entity_type_id] > 0:
                await ui.message(
                    ngettext(
                        "Privatized {count} {entity_type} entity, because it is associated with private information.",
                        "Privatized {count} {entity_type} entities, because they are associated with private information.",
                        newly_privatized[entity_type_id],
                    ).format(
                        entity_type=Quote(entity_type_id),
                    ),
                    Severity.INFO,
                )
