"""
Test utilities for :py:mod:`betty.locale`.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.pathlib", "betty.test", "difflib", "pathlib", "tempfile"}

import difflib
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, final

from betty.classtools.mixin import mixin
from betty.pathlib import resolve_path
from betty.test import AbstractMethod

if TYPE_CHECKING:
    from collections.abc import Iterator

    from betty.pathlib import StrPath


@final
@mixin
class PotFileTestMixin:
    """
    A mixin for testing that a ``*.pot`` file is up to date.
    """

    def __readlines(self, asset_directory: StrPath) -> Iterator[str]:
        with open(
            resolve_path(asset_directory) / "locale" / "betty.pot",
            encoding="utf-8",
        ) as f:
            return filter(
                lambda line: (
                    not line.startswith((
                        "# Copyright (C) ",
                        "# FIRST AUTHOR <EMAIL@ADDRESS>, ",
                        '"POT-Creation-Date: ',
                        '"PO-Revision-Date: ',
                        '"Generated-By: ',
                    ))
                ),
                f.readlines(),
            )

    def asset_directory(self) -> StrPath:
        """
        The asset directory path containing the translations that are being tested.
        """
        raise AbstractMethod

    def command(self) -> str:
        """
        The command to suggest the developer runs in case the translations are out of date.
        """
        raise AbstractMethod

    async def update_translations(
        self, output_asset_directory_override: Path, /
    ) -> None:
        """
        Update the translations into the given directory.
        """
        raise AbstractMethod

    @final
    async def test(self) -> None:
        """
        Test the translations.
        """
        with TemporaryDirectory() as working_directory:
            await self.update_translations(Path(working_directory))
            actual_pot_contents = self.__readlines(self.asset_directory())
            expected_pot_contents = self.__readlines(working_directory)
            diff = difflib.unified_diff(
                list(actual_pot_contents),
                list(expected_pot_contents),
            )
            assert len(list(diff)) == 0, (
                f"The gettext *.po files are not up to date. Did you run `{self.command()}`?"
            )
