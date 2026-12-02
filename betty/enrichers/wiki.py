"""Integrate Betty with `Wikipedia <https://wikipedia.org>`_."""

from __future__ import annotations

__lazy_modules__ = {"betty.jobs.populate_wiki_entity"}

from typing import TYPE_CHECKING, Self, final, override

from betty.attrs.owner import OwnerAttr
from betty.datas.aggregate.record.object import Object, ObjectDefinition
from betty.datas.bool import BoolDefinition
from betty.enrichers.populate_links import PopulateLinks
from betty.factory import DataManufacturable, Manufacturable
from betty.freezers.attr import AttrFreezable
from betty.jobs.populate_wiki_entity import PopulateWikiEntity
from betty.load import Enricher, EnricherDefinition
from betty.localizables.gettext import _
from betty.project import Project
from betty.sample import Sample, Size
from betty.service_providers.wiki import Wiki as WikiExtension

if TYPE_CHECKING:
    from betty.job.scheduler import Scheduler


class _WikiConfig:
    populate_images = OwnerAttr(
        BoolDefinition(
            label=_("Populate images"),
            description=_(
                "Whether to download additional images found through Wikipedia links in the ancestry"
            ),
        )
    ).default(lambda: True)
    """
    Whether to populate entities with Wikimedia images after loading ancestries.
    """


@final
@ObjectDefinition(
    label=_("Wiki enricher configuration"),
    samples=(
        Sample(lambda: WikiConfig(), label="Minimal", size=Size.MINIMAL),
        Sample(lambda: WikiConfig(populate_images=False), label="Full", size=Size.FULL),
    ),
)
class WikiConfig(_WikiConfig, Object, AttrFreezable):
    """
    Configuration for the :py:class:`betty.enrichers.wiki.Wiki` enricher.

    .. data:: betty.enrichers.wiki:WikiConfig
    """

    def __init__(self, *, populate_images: bool = True):
        super().__init__()
        self.populate_images = populate_images


@final
@EnricherDefinition(
    "wiki",
    label="Wiki",
    description=_(
        "Enrich your ancestry with information from Wikipedia and Wikimedia Commons"
    ),
    requires={
        Project.enrichers.require(PopulateLinks),
        Project.service_providers.require(WikiExtension),
    },
)
class Wiki(_WikiConfig, Enricher, DataManufacturable[WikiConfig], Manufacturable):
    """
    .. plugin:: enricher:wiki.

    Links
    -----
    For the extension to know where to look for information, simply add a single link to a human-readable Wikipedia page to that entity's links.

    Ancestry enrichment
    -------------------
    The extension will attempt the following for any entity that has a Wikipedia link:

    - for places, add coordinates if a place has none already
    - for any entity, add additional links to the translations of the given Wikipedia page
    - for any entity that has files, add the primary image of the linked Wikipedia page
    """

    def __init__(self, *, project: Project, populate_images: bool | None = None):
        super().__init__()
        self._project = project
        self.populate_images = True if populate_images is None else populate_images

    @override
    @classmethod
    def new_data_cls(cls) -> type[WikiConfig]:
        return WikiConfig

    @override
    @Project.require
    @classmethod
    async def new(cls, project: Project, data: WikiConfig | None = None, /) -> Self:
        return cls(
            populate_images=None if data is None else data.populate_images,
            project=project,
        )

    @override
    async def enrich(self, scheduler: Scheduler, /) -> None:
        await scheduler.add(
            *(
                PopulateWikiEntity(entity, project=self._project)
                for entity in self._project.ancestry
            )
        )
