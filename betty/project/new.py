"""
Create new projects.
"""

from __future__ import annotations

__lazy_modules__ = {
    "asyncio",
    "betty.localizables.gettext",
    "betty.portable.file",
    "betty.user",
}

from asyncio import gather
from typing import TYPE_CHECKING

from betty.localizables.gettext import _
from betty.portable.file import dump_file
from betty.user import Severity

if TYPE_CHECKING:
    from betty.app import App
    from betty.pathlib import StrPath
    from betty.project import ProjectConfig


async def new(
    app: App, configuration: ProjectConfig, configuration_file: StrPath, /
) -> None:
    """
    Create a new project.
    """
    await dump_file(
        configuration.definition.porter.dump(configuration),
        configuration_file,
        serializers=await gather(*app.serializers),
    )
    await app.ui.message(
        _("Saved your project to {configuration_file}.").format(
            configuration_file=str(configuration_file)
        ),
        Severity.CONFIRM,
    )
