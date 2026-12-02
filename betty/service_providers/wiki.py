"""Integrate Betty with `Wikipedia <https://wikipedia.org>`_."""

from __future__ import annotations

__lazy_modules__ = {
    "asyncio",
    "betty.copyright_notices.wikipedia_contributors",
    "betty.wiki",
    "betty.wiki.client",
}

from asyncio import gather
from typing import Self, final, override

from betty.copyright_notices.wikipedia_contributors import WikipediaContributors
from betty.factory import Manufacturable
from betty.project import Project
from betty.service_provider import ServiceProvider, ServiceProviderDefinition
from betty.services.simple import service
from betty.wiki import populator as populator_api
from betty.wiki.client import Client


@final
@ServiceProviderDefinition("wiki", label="Wiki")
class Wiki(ServiceProvider[Project], Manufacturable):
    """
    .. plugin:: service-provider:wiki.
    """

    @override
    @Project.require
    @classmethod
    async def new(cls, project: Project, /) -> Self:
        return cls(services=project)

    @service
    async def client(self) -> Client:
        """
        The API client.
        """
        return Client(
            download_directory=self.level.app.binary_file_cache.with_scope(
                "wiki-client"
            ).directory,
            http_client=await self.level.app.http_client,
            media_types=self.level.app.media_types,
            ui=self.level.app.ui,
        )

    @service
    async def populator(self) -> populator_api.Populator:
        """
        The ancestry populator.
        """
        copyright_notice, http_client = await gather(
            self.level.factory.new(WikipediaContributors), self.client
        )
        return populator_api.Populator(
            self.level.ancestry,
            list(self.level.locales.keys()),
            self.level.localizers,
            http_client,
            copyright_notice,
            ui=self.level.app.ui,
        )
