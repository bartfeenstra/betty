"""
Plugin instance services.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, override

from betty.definition.cls import ClsDefinition
from betty.localizables.gettext import _
from betty.plugin import PluginDefinition
from betty.plugin.factory import ManufacturablePlugin, PluginManufacturer
from betty.requirements.service import UnmetServiceRequirement
from betty.services.plugin import (
    PluginServiceManager,
    ResolvableServiceLevelHasPluginServices,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ty_extensions import Intersection


class PluginInstanceServiceManager[
    OwnerT: ResolvableServiceLevelHasPluginServices,
    DefinitionT: Intersection[PluginDefinition, ClsDefinition],
    GetServiceT,
    PluginManufacturerT: PluginManufacturer,
    PluginT,
](
    PluginServiceManager[
        OwnerT,
        DefinitionT,
        GetServiceT,
        ManufacturablePlugin[DefinitionT, PluginManufacturerT, PluginT],
    ]
):
    """
    A service containing plugin instances.
    """

    @override
    async def prepare_plugins(
        self,
        owner: OwnerT,
        /,
        *plugins: ManufacturablePlugin[DefinitionT, PluginManufacturerT, PluginT],
    ) -> Iterable[ManufacturablePlugin[DefinitionT, PluginManufacturerT, PluginT]]:
        # Deduplicate init plugins, ensuring there is at most one per plugin ID, where manufacturers override any other
        # init plugin definitions.
        deduplicated_plugins = {}
        for plugin in plugins:
            plugin_id = self.resolve_init_plugin_id(plugin)
            if plugin_id in deduplicated_plugins:
                if isinstance(deduplicated_plugins[plugin_id], PluginManufacturer):
                    if isinstance(plugin, PluginManufacturer):
                        raise UnmetServiceRequirement(
                            self,
                            _(
                                "Cannot add more than one manufacturer for the {plugin} {plugin_type} plugin to the {service} service."
                            ).format(
                                plugin=plugin_id,
                                plugin_type=self.plugin_type.definition.label,
                                service=self.ownership.fully_qualified_name,
                            ),
                        )
                else:
                    deduplicated_plugins[plugin_id] = plugin
            else:
                deduplicated_plugins[plugin_id] = plugin
        return await super().prepare_plugins(owner, *deduplicated_plugins.values())
