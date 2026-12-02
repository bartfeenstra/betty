"""
Provide tools to integrate extensions with `npm <https://www.npmjs.com/>`_.

This module is internal.
"""

from __future__ import annotations

__lazy_modules__ = {"betty", "betty.localizables.gettext", "betty.localizables.markup"}

import sys
from typing import TYPE_CHECKING, final

from betty import subprocess
from betty.localizables.gettext import _
from betty.localizables.markup import Quote
from betty.requirement import UnmetRequirement

if TYPE_CHECKING:
    from asyncio import subprocess as aiosubprocess
    from collections.abc import Sequence

    from betty.pathlib import StrPath
    from betty.user.ui import Ui


@final
class NpmUnavailable(UnmetRequirement, RuntimeError):
    """
    An error raised when npm is unavailable.
    """

    def __init__(self):
        super().__init__(
            _(
                "npm ({npm_url}) must be available for features that require Node.js packages to be installed. Ensure that the {npm_executable} executable is available in your PATH."
            ).format(npm_url="https://www.npmjs.com/", npm_executable=Quote("npm"))
        )


async def npm(
    arguments: Sequence[str], cwd: StrPath | None = None, *, ui: Ui
) -> aiosubprocess.Process:
    """
    Run an npm command.
    """
    try:
        return await subprocess.run_process(
            ["npm", *arguments],
            cwd=cwd,
            # Use a shell on Windows so subprocess can find the executables it needs (see
            # https://bugs.python.org/issue17023).
            shell=sys.platform.startswith("win32"),
            ui=ui,
        )
    except FileNotFoundError:
        raise NpmUnavailable() from None
