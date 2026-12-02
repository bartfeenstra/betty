from __future__ import annotations  # noqa: D100

__lazy_modules__ = {"asyncio", "betty.servers"}

import asyncio
from typing import TYPE_CHECKING, Self, final, override

from betty.app import App
from betty.console import Command, CommandDefinition, CommandResult
from betty.factory import Manufacturable
from betty.localizables.gettext import _
from betty.servers import documentation

if TYPE_CHECKING:
    from argparse import ArgumentParser

    from betty.console import CommandFunction


@final
@CommandDefinition(
    "docs",
    label=_("View the documentation"),
    description=_(
        "View Betty's interactive documentation. This will open your web browser."
    ),
)
class Docs(Manufacturable, Command):
    """
    .. plugin:: command:docs.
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
        return self._command_function

    async def _command_function(self) -> CommandResult:
        server = documentation.DocumentationServer(
            self._app.binary_file_cache.with_scope("documentation").directory,
            ui=self._app.ui,
        )
        async with server:
            await server.show()
            await self._wait_forever()

    async def _wait_forever(self) -> None:
        while True:
            await asyncio.sleep(999)
