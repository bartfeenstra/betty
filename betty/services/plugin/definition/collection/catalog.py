"""
Keyed plugin definitions services.
"""

from __future__ import annotations

from typing import final

from betty.definition import ResolvableDefinition
from betty.plugin import PluginDefinition
from betty.services.plugin import ResolvableServiceLevelHasPluginServices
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
        ResolvableServiceLevelHasPluginServices,
        DefinitionT,
        PluginServiceCatalog[DefinitionT, DefinitionT],
    ],
    CatalogPluginServiceManager[
        ResolvableServiceLevelHasPluginServices,
        DefinitionT,
        DefinitionT,
        ResolvableDefinition[DefinitionT],
    ],
):
    """
    A service of plugin definitions keyed by their IDs.
    """

    # @todo Move this elsewhere, and make it reusable?
    def service(self, new_service: Callable, /) -> PluginDefinitionsService:
        raise NotImplementedError

    # @todo Do we want this too?
    def service_item(self, new_service: Callable, /) -> PluginDefinitionsService:
        raise NotImplementedError
