"""
Keyed plugin definitions services.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.plugin"}

from typing import final

from betty.definition import ResolvableDefinition
from betty.plugin import PluginDefinition
from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.collection.catalog import (
    CatalogPluginServiceManager,
    PluginServiceCatalog,
)
from betty.services.plugin.definition.collection import (
    CollectionPluginDefinitionServiceManager,
)


@final
class PluginDefinitionsService[DefinitionT: PluginDefinition](
    CollectionPluginDefinitionServiceManager[
        PluginServiceContainer,
        DefinitionT,
        PluginServiceCatalog[DefinitionT, DefinitionT],
    ],
    CatalogPluginServiceManager[
        PluginServiceContainer,
        DefinitionT,
        DefinitionT,
        ResolvableDefinition[DefinitionT],
    ],
):
    """
    A service of plugin definitions keyed by their IDs.
    """
