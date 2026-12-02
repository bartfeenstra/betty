from __future__ import annotations  # noqa: D100

__lazy_modules__ = {
    "betty",
    "betty.argparse",
    "betty.assertions.directory",
    "betty.asset",
    "betty.job",
    "betty.plugin.error",
}

from typing import TYPE_CHECKING, Self, final, override

from betty import gettext
from betty.app import App
from betty.argparse import assertion_to_argument_type
from betty.assertions.directory import assert_directory
from betty.asset import AssetDirectoryDefinition
from betty.console import Command, CommandDefinition, CommandResult
from betty.factory import Manufacturable
from betty.job import Context
from betty.localizables.gettext import _
from betty.plugin.error import PluginNotFound

if TYPE_CHECKING:
    from argparse import ArgumentParser
    from collections.abc import Mapping
    from pathlib import Path

    from betty.console import CommandFunction


@final
@CommandDefinition(
    "update-translations",
    label=_("Update existing translations"),
)
class UpdateTranslations(Manufacturable, Command):
    """
    .. plugin:: command:update-translations.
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
        assets: Mapping[str, AssetDirectoryDefinition] = {
            asset.id: asset
            async for asset in self._app.plugins[AssetDirectoryDefinition]
        }

        def _assert_asset(asset_id: str) -> AssetDirectoryDefinition:
            try:
                asset = assets[asset_id]
            except KeyError:
                raise PluginNotFound(
                    AssetDirectoryDefinition, asset_id, assets.keys()
                ) from None
            return asset

        parser.add_argument(
            "output",
            type=assertion_to_argument_type(
                _assert_asset, localizer=self._app.ui.localizer
            ),
        )
        parser.add_argument(
            "inputs",
            type=assertion_to_argument_type(
                assert_directory(), localizer=self._app.ui.localizer
            ),
            nargs="+",
        )
        parser.add_argument(
            "--exclude",
            action="append",
            type=assertion_to_argument_type(
                assert_directory(), localizer=self._app.ui.localizer
            ),
            default=[],
            dest="excludes",
        )
        return self._command_function

    async def _command_function(
        self,
        output: AssetDirectoryDefinition,
        inputs: tuple[Path],
        excludes: tuple[Path],
    ) -> CommandResult:
        async with self._app.ui.progress(_("Updating translations...")) as progress:
            context = Context(progress=progress)
            await gettext.update_translations(
                output.assets, inputs, excludes, context=context
            )
