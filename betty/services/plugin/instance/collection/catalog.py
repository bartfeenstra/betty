"""
Multiple plugin instances services.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.definition.cls", "betty.plugin", "ty_extensions"}

from typing import final

from ty_extensions import Intersection

from betty.asyncio import ReAwaitable
from betty.definition.cls import ClsDefinition
from betty.plugin import PluginDefinition
from betty.plugin.factory import ManufacturablePlugin, PluginManufacturer
from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.collection.catalog import (
    CatalogPluginServiceManager,
    PluginServiceCatalog,
)
from betty.services.plugin.instance.collection import (
    CollectionPluginInstanceServiceManager,
)


@final
class PluginInstancesService[
    DefinitionT: Intersection[PluginDefinition, ClsDefinition],
    PluginManufacturerT: PluginManufacturer,
    PluginT,
](
    CollectionPluginInstanceServiceManager[
        PluginServiceContainer,
        DefinitionT,
        PluginServiceCatalog[DefinitionT, ReAwaitable[PluginT]],
        PluginManufacturerT,
        PluginT,
    ],
    CatalogPluginServiceManager[
        PluginServiceContainer,
        DefinitionT,
        ReAwaitable[PluginT],
        ManufacturablePlugin[DefinitionT, PluginManufacturerT, PluginT],
    ],
):
    """
    A service of plugins keyed by their IDs.
    """
