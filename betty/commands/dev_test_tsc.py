from __future__ import annotations  # noqa: D100

__lazy_modules__ = {"subprocess"}

import sys
from subprocess import CalledProcessError, check_call
from typing import TYPE_CHECKING, final, override

from betty.commands._dev import DevCommand
from betty.console import CommandDefinition, CommandResult

if TYPE_CHECKING:
    from argparse import ArgumentParser

    from betty.console import CommandFunction


@final
@CommandDefinition("dev-test-tsc", label="Run tsc tests")
class DevTestTsc(DevCommand):
    """
    .. plugin:: command:dev-test-tsc.
    """

    @override
    async def configure(self, parser: ArgumentParser, /) -> CommandFunction:
        return self._command_function

    async def _command_function(self) -> CommandResult:
        with self._error_unexpected_recoverable(CalledProcessError):
            check_call(
                [
                    "node_modules/.bin/tsc",
                    "--noEmit",
                    "--allowImportingTsExtensions",
                ],
                shell=sys.platform.startswith("win32"),
            )
