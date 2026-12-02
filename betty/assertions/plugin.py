"""
Plugin assertions.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.assertions.str",
    "betty.exception",
    "betty.localizables.gettext",
    "betty.localizables.markup",
    "betty.pipeline",
    "betty.plugin",
}

from typing import TYPE_CHECKING, Any

from betty.assertions.str import assert_str
from betty.exception import HumanFacingException
from betty.localizables.gettext import _
from betty.localizables.markup import Paragraph, Quote, do_you_mean
from betty.pipeline import Inlet, Pipeline
from betty.plugin import PluginDefinition

if TYPE_CHECKING:
    from collections.abc import Collection


def assert_plugin[DefinitionT: PluginDefinition](
    available_plugins: Collection[DefinitionT],
) -> Pipeline[Any, DefinitionT]:
    """
    Assert that a value is a plugin ID.
    """

    def _assert(
        value: Any,
    ) -> DefinitionT:
        plugin_id = assert_str()(value)
        for plugin in available_plugins:
            if plugin.id == plugin_id:
                return plugin
        raise HumanFacingException(
            Paragraph(
                _("Unknown plugin {plugin}.").format(plugin_id=Quote(plugin_id)),
                do_you_mean(*(f'"{plugin.id}"' for plugin in available_plugins)),
            )
        ) from None

    return Inlet(_assert)
