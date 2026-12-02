from __future__ import annotations  # noqa: D100

__lazy_modules__ = {
    "asyncio",
    "betty.demo",
    "betty.demo.project",
    "betty.job",
    "betty.servers",
}

import asyncio
from typing import TYPE_CHECKING, Self, final, override

from betty.app import App
from betty.console import Command, CommandDefinition, CommandResult
from betty.demo import generate
from betty.demo.project import create_project
from betty.factory import Manufacturable
from betty.job import Context
from betty.localizables.gettext import _
from betty.servers import demo

if TYPE_CHECKING:
    from argparse import ArgumentParser

    from betty.console import CommandFunction


@final
@CommandDefinition("demo", label=_("Explore a demonstration site"))
class Demo(Manufacturable, Command):
    """
    .. plugin:: command:demo.
    """

    def __init__(self, app: App, /):
        self._app = app

    @override
    @App.require
    @classmethod
    async def new(cls, app: App, /) -> Self:
        return cls(app)

    @override
    async def configure(self, parser: ArgumentParser, /) -> CommandFunction:
        parser.add_argument(
            "--path",
            help="The path to the project directory to generate the demonstration site into instead of serving the site in a browser window.",
        )
        parser.add_argument(
            "--url",
            help="The site's public project URL. Used only when `--path` is given.",
        )
        return self._command_function

    async def _command_function(
        self, *, path: str | None, url: str | None
    ) -> CommandResult:
        if path is None:
            async with demo.DemoServer(self._app) as server:
                await server.show()
                await self._wait_forever()
        else:
            project = await create_project(self._app, path, url=url)
            async with (
                project,
                project.app.ui.progress(_("Generating site…")) as progress,
            ):
                context = Context(progress=progress)
                await generate.generate_with_cleanup(project, context=context)

    async def _wait_forever(self) -> None:
        while True:
            await asyncio.sleep(999)
