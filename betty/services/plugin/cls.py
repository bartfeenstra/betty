"""
Classed plugin services.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ty_extensions import Intersection

from betty.asyncio import LazyReAwaitable, ReAwaitable
from betty.definition.cls import ClsDefinition
from betty.life_cycle import Bootstrappable, Shutdownable
from betty.plugin import PluginDefinition
from betty.service_level import resolve_service_level
from betty.services.plugin import ResolvableServiceLevelHasPluginServices

if TYPE_CHECKING:
    from betty.plugin.factory import ManufacturablePlugin, PluginManufacturer


def new_instance[
    OwnerT: ResolvableServiceLevelHasPluginServices,
    DefinitionT: Intersection[PluginDefinition, ClsDefinition],
    PluginT,
](
    owner: OwnerT,
    # @todo
    # item: ManufacturablePlugin[DefinitionT, PluginManufacturerT, PluginT],
    item: ManufacturablePlugin[DefinitionT, PluginManufacturer, PluginT],
    /,
) -> ReAwaitable[PluginT]:
    """
    Create a new plugin instance service item from its init value.
    """
    services = resolve_service_level(owner)

    async def _get_plugin() -> PluginT:
        plugin = await services.factory.new(
            item.cls if isinstance(item, ClsDefinition) else item
        )
        if isinstance(plugin, Bootstrappable | Shutdownable):
            await owner.life_cycle.bind(plugin)
        return plugin

    return LazyReAwaitable(_get_plugin)
