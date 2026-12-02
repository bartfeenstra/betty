"""
Provide a subprocess API.
"""

from __future__ import annotations

__lazy_modules__ = {"asyncio", "betty.localizables.gettext", "betty.user"}

import os
import subprocess
from asyncio import create_subprocess_exec, create_subprocess_shell
from subprocess import PIPE
from typing import TYPE_CHECKING, override

from betty.localizables.gettext import _
from betty.user import Severity

if TYPE_CHECKING:
    from asyncio.subprocess import Process
    from collections.abc import Sequence

    from betty.pathlib import StrPath
    from betty.user.ui import Ui


class SubprocessError(Exception):
    """
    Raised when a subprocess failed.
    """


class CalledSubprocessError(subprocess.CalledProcessError, SubprocessError):
    """
    Raised when a subprocess was successfully invoked, but subsequently failed during its own execution.
    """

    @override
    def __str__(self):
        message = super().__str__()
        if self.stdout:
            message += "\nstdout:\n" + self.stdout
        if self.stderr:
            message += "\nstderr:\n" + self.stderr
        return message


class FileNotFound(FileNotFoundError, SubprocessError):
    """
    Raised when a command could not be found.
    """


async def run_process(
    runnee: Sequence[str],
    cwd: StrPath | None = None,
    shell: bool = False,
    *,
    ui: Ui,
) -> Process:
    """
    Run a command in a subprocess.

    :raise betty.subprocess.SubprocessError:
    """
    command = " ".join(runnee)
    await ui.message(
        _("Running subprocess `{command}`…").format(command=command), Severity.DEBUG
    )

    try:
        if shell:
            process = await create_subprocess_shell(
                " ".join(runnee), cwd=cwd, stderr=PIPE, stdout=PIPE
            )
        else:
            process = await create_subprocess_exec(
                *runnee, cwd=cwd, stderr=PIPE, stdout=PIPE
            )
        stdout, stderr = await process.communicate()
    except FileNotFoundError as error:
        await ui.message(str(error), Severity.DEBUG)
        raise FileNotFound(str(error)) from None

    if process.returncode != 0 or ui.shows(Severity.DEBUG):
        stdout_str = "\n".join(stdout.decode().split(os.linesep))
        stderr_str = "\n".join(stderr.decode().split(os.linesep))

        if stdout_str:
            await ui.message(
                _("Subprocess `{command}` stdout:\n{stdout}").format(
                    command=command, stdout=stdout_str
                ),
                Severity.DEBUG,
            )
        if stderr_str:
            await ui.message(
                _("Subprocess `{command}` stderr:\n{stderr}").format(
                    command=command, stderr=stderr_str
                ),
                Severity.DEBUG,
            )

        if process.returncode != 0:
            assert process.returncode is not None
            raise CalledSubprocessError(
                process.returncode,
                " ".join(runnee),
                stdout_str,
                stderr_str,
            )

    return process
