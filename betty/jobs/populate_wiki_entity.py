"""
Jobs to populate entities using Wikimedia data.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.entities.link",
    "betty.jobs.populate_link",
    "betty.service_providers.wiki",
}

from typing import TYPE_CHECKING, final, override

from betty.entities.link import Link
from betty.job import Job
from betty.jobs.populate_link import PopulateLink
from betty.service_providers.wiki import Wiki

if TYPE_CHECKING:
    from betty.entity import Entity
    from betty.job.scheduler import Scheduler
    from betty.project import Project


@final
class PopulateWikiEntity(Job):
    """
    Populate an entity using Wikimedia data.
    """

    def __init__(self, entity: Entity, /, *, project: Project):
        super().__init__(
            self.id_for(entity),
            dependents={PopulateLink.id_for(entity)}
            if isinstance(entity, Link)
            else (),
        )
        self._project = project
        self._entity = entity

    @classmethod
    def id_for(cls, entity: Entity, /) -> str:
        """
        Get the job ID.
        """
        return f"wiki:populate:{entity.definition.id}:{entity.id}"

    @override
    async def do(self, scheduler: Scheduler, /) -> None:
        wiki = await self._project.service_providers[Wiki]
        populator = await wiki.populator
        await populator.populate(self._entity)
