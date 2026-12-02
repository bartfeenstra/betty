"""
Serve the demonstration site.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.demo",
    "betty.demo.project",
    "betty.job",
    "betty.localizables.gettext",
    "betty.servers",
    "contextlib",
}

from contextlib import AsyncExitStack
from typing import TYPE_CHECKING, final, override

from betty.demo import generate
from betty.demo.project import create_project
from betty.job import Context
from betty.localizables.gettext import _
from betty.server import Server, ServerNotStarted
from betty.servers import project_builtin

if TYPE_CHECKING:
    from betty.app import App


@final
class DemoServer(Server):
    """
    Serve the Betty demonstration site.
    """

    def __init__(self, app: App, /):
        super().__init__(ui=app.ui)
        self._app = app
        self._server: Server | None = None
        self._exit_stack = AsyncExitStack()

    @override
    @property
    def public_url(self) -> str:
        if self._server is not None:
            return self._server.public_url
        raise ServerNotStarted

    @override
    async def start(self) -> None:
        project_directory = self._app.binary_file_cache.with_scope("demo").directory
        project = await create_project(self._app, project_directory)
        await self._exit_stack.enter_async_context(project)

        try:
            async with project.app.ui.progress(_("Generating site…")) as progress:
                await generate.generate_with_cleanup(
                    project, context=Context(progress=progress)
                )
            self._server = await project_builtin.ProjectBuiltinServer.new(project)
            await self._exit_stack.enter_async_context(self._server)
        except BaseException:
            # __aexit__() is not called when __aenter__() raises an exception, so ensure we clean up our resources.
            await self.stop()
            raise

    @override
    async def stop(self) -> None:
        await self._exit_stack.aclose()
