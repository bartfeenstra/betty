"""
Single plugin instance services.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.definition.cls", "betty.plugin", "ty_extensions"}

from typing import final, override

from ty_extensions import Intersection

from betty.asyncio import ReAwaitable
from betty.definition.cls import ClsDefinition
from betty.plugin import PluginDefinition
from betty.plugin.factory import ManufacturablePlugin, PluginManufacturer
from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.instance import PluginInstanceServiceManager
from betty.services.plugin.single import SinglePluginServiceManager


@final
class PluginInstanceService[
    DefinitionT: Intersection[PluginDefinition, ClsDefinition],
    PluginManufacturerT: PluginManufacturer,
    PluginT,
](
    PluginInstanceServiceManager[
        PluginServiceContainer,
        DefinitionT,
        ReAwaitable[PluginT],
        PluginManufacturerT,
        PluginT,
    ],
    SinglePluginServiceManager[
        PluginServiceContainer,
        DefinitionT,
        ReAwaitable[PluginT],
        ManufacturablePlugin[DefinitionT, PluginManufacturerT, PluginT],
    ],
):
    """
    A single plugin service.
    """

    @override
    def new_service(self, owner: PluginServiceContainer, /) -> ReAwaitable[PluginT]:
        return self.new_plugin_instance_service_item(owner, self.get_plugins(owner)[0])
