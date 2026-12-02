"""
Generic plugin API errors.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.definition.id",
    "betty.localizables.gettext",
    "betty.localizables.markup",
    "betty.plugin",
}

from typing import TYPE_CHECKING

from betty.definition.id import resolve_id
from betty.exception import HumanFacingException
from betty.localizables.gettext import _
from betty.localizables.markup import Paragraph, Quote, do_you_mean
from betty.plugin import PluginDefinition

if TYPE_CHECKING:
    from collections.abc import Iterable

    from betty.definition.id import ResolvableId
    from betty.machine_name import ResolvableMachineName


class PluginError(Exception):
    """
    Any error originating from the Plugin API.
    """


class PluginTypeNotFound(PluginError, HumanFacingException):
    """
    Raised when a plugin type cannot be found.
    """

    def __init__(
        self,
        plugin_type_not_found: ResolvableMachineName,
        available_plugin_types: Iterable[ResolvableMachineName],
        /,
    ):
        super().__init__(
            Paragraph(
                _("Cannot find the {plugin_type} plugin type.").format(
                    plugin_type=Quote(plugin_type_not_found)
                ),
                do_you_mean(*[
                    f'"{available_plugin_type}"'
                    for available_plugin_type in available_plugin_types
                ]),
            )
        )


class PluginNotFound(PluginError, HumanFacingException):
    """
    Raised when a plugin cannot be found.
    """

    def __init__[DefinitionT: PluginDefinition](
        self,
        plugin_type: type[DefinitionT],
        plugin_not_found: ResolvableMachineName,
        available_plugins: Iterable[ResolvableId[DefinitionT]],
        /,
    ):
        super().__init__(
            Paragraph(
                _("Cannot find the {plugin_id} {plugin_type} plugin.").format(
                    plugin_type=plugin_type.definition.label,
                    plugin_id=Quote(plugin_not_found),
                ),
                do_you_mean(*[
                    f'"{resolve_id(available_plugin)}"'
                    for available_plugin in available_plugins
                ]),
            )
        )
