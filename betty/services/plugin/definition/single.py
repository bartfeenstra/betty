"""
Single plugin definition services.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.plugin"}

from typing import final, override

from betty.definition import ResolvableDefinition, resolve_definition
from betty.plugin import PluginDefinition
from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.definition import PluginDefinitionServiceManager
from betty.services.plugin.single import SinglePluginServiceManager


@final
class PluginDefinitionService[DefinitionT: PluginDefinition](
    PluginDefinitionServiceManager[PluginServiceContainer, DefinitionT, DefinitionT],
    SinglePluginServiceManager[
        PluginServiceContainer,
        DefinitionT,
        DefinitionT,
        ResolvableDefinition[DefinitionT],
    ],
):
    """
    A single plugin definition service.
    """

    @override
    def new_service(self, owner: PluginServiceContainer, /) -> DefinitionT:
        return resolve_definition(self.get_plugins(owner)[0])
