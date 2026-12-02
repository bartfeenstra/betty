"""
Integrate Betty with `Webpack <https://webpack.js.org/>`_.
"""

from __future__ import annotations

__lazy_modules__ = {
    "asyncio",
    "betty.jobs._generate_webpack_assets",
    "betty.service_providers.webpack",
    "betty.service_providers.webpack.build",
}

from asyncio import gather
from typing import TYPE_CHECKING, Self, final, override

from betty import asset_directories, css_resources
from betty.factory import Manufacturable
from betty.jinja_filters.webpack_entry_point_js import WebpackEntryPointJs
from betty.jobs._generate_webpack_assets import _GenerateWebpackAssets
from betty.js_resources import webpack_entry_point_loader
from betty.project import Project
from betty.project.generate import Generator
from betty.service_provider import ServiceProvider, ServiceProviderDefinition
from betty.service_providers.webpack import build
from betty.service_providers.webpack.build import EntryPointProvider
from betty.services.simple import service

if TYPE_CHECKING:
    from betty.job.scheduler import Scheduler


@final
@ServiceProviderDefinition(
    "webpack",
    label="Webpack",
    requires={
        Project.asset_directories.require(asset_directories.webpack),
        Project.css_resources.require(css_resources.webpack),
        Project.jinja_filters.require(WebpackEntryPointJs),
        Project.js_resources.require(webpack_entry_point_loader),
    },
)
class Webpack(Generator, ServiceProvider[Project], Manufacturable):
    """
    .. plugin:: service-provider:webpack.
    """

    @override
    @Project.require
    @classmethod
    async def new(cls, project: Project, /) -> Self:
        return cls(services=project)

    @override
    async def generate(self, scheduler: Scheduler) -> None:
        await scheduler.add(
            _GenerateWebpackAssets(
                builder=await self.builder,
                cache_directory=self.level.binary_file_cache.with_scope(
                    "webpack"
                ).directory,
                www_directory=self.level.www_directory,
            )
        )

    @service
    async def builder(self) -> build.Builder:
        """
        The Webpack builder.
        """
        return build.Builder(
            [
                extension
                for extension in await gather(*self.level.service_providers)
                if isinstance(extension, EntryPointProvider)
            ],
            self.level.debug,
            await self.level.jinja,
            self.level.root_path,
            ui=self.level.app.ui,
        )
