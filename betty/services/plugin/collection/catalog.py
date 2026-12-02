"""
Multiple-item plugin services.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.collection.catalog",
    "betty.collections.catalog.dict",
    "betty.definition.id",
    "betty.machine_name",
    "betty.plugin",
    "betty.services.plugin",
}

from typing import final, override

from betty.collection.catalog import Catalog
from betty.collections.catalog.dict import FrozenDictCatalog
from betty.definition.id import ResolvableId, resolve_id
from betty.machine_name import MachineName
from betty.plugin import PluginDefinition
from betty.plugin.error import PluginNotFound
from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.collection import CollectionPluginServiceManager

type PluginServiceCatalog[DefinitionT: PluginDefinition, ItemT] = Catalog[
    MachineName, ResolvableId[DefinitionT], ItemT
]


class _PluginNotFound(PluginNotFound, KeyError):
    pass


class CatalogPluginServiceManager[
    OwnerT: PluginServiceContainer,
    DefinitionT: PluginDefinition,
    GetServiceItemT,
    InitT,
](
    CollectionPluginServiceManager[
        OwnerT,
        DefinitionT,
        PluginServiceCatalog[DefinitionT, GetServiceItemT],
        GetServiceItemT,
        InitT,
    ]
):
    """
    A service containing a catalog of plugin items.
    """

    @final
    @override
    def new_service(
        self, owner: OwnerT, /
    ) -> PluginServiceCatalog[DefinitionT, GetServiceItemT]:
        return FrozenDictCatalog[
            MachineName, ResolvableId[DefinitionT], GetServiceItemT
        ](
            {
                self.resolve_init_plugin_id(plugin): self.new_service_item(
                    owner, plugin
                )
                for plugin in self.get_plugins(owner)
            },
            key=resolve_id,
        )
