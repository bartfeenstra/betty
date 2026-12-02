from __future__ import annotations  # noqa: D100

__lazy_modules__ = {
    "asyncio",
    "betty.argparse",
    "betty.assertions.locale",
    "betty.locale",
    "betty.portable.file",
    "betty.user",
}

from asyncio import gather
from typing import TYPE_CHECKING, Self, final, override

from betty.app import App, AppConfig
from betty.argparse import assertion_to_argument_type
from betty.assertions.locale import assert_locale
from betty.console import Command, CommandDefinition, CommandResult
from betty.factory import Manufacturable
from betty.locale import default_locale, to_language_tag
from betty.localizables.gettext import _
from betty.portable.file import assert_load_file, dump_file
from betty.user import Severity

if TYPE_CHECKING:
    from argparse import ArgumentParser

    from babel import Locale

    from betty.console import CommandFunction


@final
@CommandDefinition("config", label=_("Configure Betty"))
class Config(Manufacturable, Command):
    """
    .. plugin:: command:config.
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
            "--locale",
            default=default_locale,
            help=self._app.ui.localizer.translate._(
                "Set the locale for Betty's user interface. This must be an IETF BCP 47 language tag."
            ),
            type=assertion_to_argument_type(
                assert_locale, localizer=self._app.ui.localizer
            ),
        )
        return self._command_function

    async def _command_function(self, *, locale: Locale) -> CommandResult:
        serializers = await gather(*self._app.serializers)

        if AppConfig.file.exists():
            updated_configuration = AppConfig.definition.porter.load(
                assert_load_file(serializers=serializers)(AppConfig.file)
            )
        else:
            updated_configuration = AppConfig()
        updated_configuration.locale = locale
        await self._app.ui.message(
            _("Next time, Betty will talk to you in {locale}").format(
                locale=locale.get_display_name() or to_language_tag(locale)
            ),
            Severity.CONFIRM,
        )

        await dump_file(
            AppConfig.definition.porter.dump(updated_configuration),
            AppConfig.file,
            serializers=serializers,
        )
