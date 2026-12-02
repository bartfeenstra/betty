"""
The ancestry data loading API.
"""

from __future__ import annotations

__lazy_modules__ = {
    "asyncio",
    "betty.concurrent",
    "betty.job",
    "betty.job.executor.asyncio",
    "betty.job.scheduler.default",
    "functools",
}

from abc import ABCMeta, abstractmethod
from asyncio import gather
from functools import partial
from typing import TYPE_CHECKING, final

from betty.concurrent import max_strands
from betty.definition import HasDefinition
from betty.definition.cls import ClsDefinition
from betty.definition.human_facing import HumanFacingDefinition
from betty.job import Context
from betty.job.executor.asyncio import AsyncExecutor
from betty.job.scheduler.default import DefaultScheduler
from betty.localizables.gettext import _, ngettext
from betty.plugin import PluginDefinition, PluginTypeDefinition
from betty.plugin.factory import (
    ManufacturablePlugin,
    PluginManufacturer,
    PluginManufacturerDefinition,
    ResolvablePluginManufacturer,
)

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Collection

    from betty.job.scheduler import Scheduler
    from betty.localizer import AnyLocalizable
    from betty.machine_name import ResolvableMachineName
    from betty.project import Project
    from betty.requirement import Requires


class Loader(HasDefinition["LoaderDefinition"], metaclass=ABCMeta):
    """
    An ancestry data loader.
    """

    @abstractmethod
    async def load(self, scheduler: Scheduler, /) -> None:
        """
        Load ancestry data.
        """


@final
@PluginTypeDefinition(
    "loader",
    label=_("Loader"),
    label_plural=_("Loaders"),
    label_countable=ngettext("{count} loader", "{count} loaders"),
)
class LoaderDefinition(HumanFacingDefinition, ClsDefinition[Loader], PluginDefinition):
    """
    .. plugin_type:: loader.
    """

    def __init__(
        self,
        loader_id: ResolvableMachineName,
        *,
        auto: bool = False,
        label: AnyLocalizable,
        description: AnyLocalizable | None = None,
        requires: Requires = (),
    ):
        super().__init__(
            loader_id,
            auto=auto,
            label=label,
            description=description,
            requires=requires,
        )


@final
@PluginManufacturerDefinition(LoaderDefinition)
class LoaderManufacturer(PluginManufacturer[LoaderDefinition, Loader]):
    """
    The loader manufacturer.
    """


type ResolvableLoaderManufacturer = ResolvablePluginManufacturer[
    LoaderDefinition, LoaderManufacturer
]


type ManufacturableLoader = ManufacturablePlugin[
    LoaderDefinition, LoaderManufacturer, Loader
]


class Enricher(HasDefinition["EnricherDefinition"], metaclass=ABCMeta):
    """
    An ancestry data enricher.
    """

    @abstractmethod
    async def enrich(self, scheduler: Scheduler, /) -> None:
        """
        Enrich ancestry data.
        """


@final
@PluginTypeDefinition(
    "enricher",
    label=_("Enricher"),
    label_plural=_("Enrichers"),
    label_countable=ngettext("{count} enricher", "{count} enrichers"),
)
class EnricherDefinition(
    HumanFacingDefinition, ClsDefinition[Enricher], PluginDefinition
):
    """
    .. plugin_type:: enricher.
    """

    def __init__(
        self,
        enricher_id: ResolvableMachineName,
        *,
        auto: bool = False,
        label: AnyLocalizable,
        description: AnyLocalizable | None = None,
        requires: Requires = (),
    ):
        super().__init__(
            enricher_id,
            auto=auto,
            label=label,
            description=description,
            requires=requires,
        )


@final
@PluginManufacturerDefinition(EnricherDefinition)
class EnricherManufacturer(PluginManufacturer[EnricherDefinition, Enricher]):
    """
    The enricher manufacturer.
    """


type ResolvableEnricherManufacturer = ResolvablePluginManufacturer[
    EnricherDefinition, EnricherManufacturer
]


type ManufacturableEnricher = ManufacturablePlugin[
    EnricherDefinition, EnricherManufacturer, Enricher
]


async def load(project: Project, *, context: Context | None = None) -> None:
    """
    Load an ancestry.
    """
    if context is None:
        context = Context()

    await _do_jobs(
        project,
        context,
        await gather(*project.loaders),
        lambda scheduler, loader: loader.load(scheduler),
    )
    await _do_jobs(
        project,
        context,
        await gather(*project.enrichers),
        lambda scheduler, enricher: enricher.enrich(scheduler),
    )

    project.ancestry.freeze()


async def _do_jobs[PluginT](
    project: Project,
    context: Context,
    plugins: Collection[PluginT],
    callback: Callable[[Scheduler, PluginT], Awaitable[None]],
) -> None:
    scheduler = DefaultScheduler(context=context, ui=project.app.ui)
    async with AsyncExecutor(scheduler, concurrency=max_strands):
        await gather(*map(partial(callback, scheduler), plugins))
        await scheduler.release()
        await scheduler.complete()
