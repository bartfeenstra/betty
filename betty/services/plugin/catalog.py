"""
Plugin catalog services.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from betty.collection.catalog import Catalog
from betty.collections.catalog.dict import FrozenDictCatalog
from betty.definition.id import ResolvableId, resolve_id
from betty.machine_name import MachineName
from betty.plugin import PluginDefinition

if TYPE_CHECKING:
    from collections.abc import Mapping

type PluginServiceCatalog[DefinitionT: PluginDefinition, ItemT] = Catalog[
    MachineName, ResolvableId[DefinitionT], ItemT
]


def new_catalog[OwnerT, DefinitionT: PluginDefinition, PluginT](
    _owner: OwnerT, new: Mapping[MachineName, PluginT], /
) -> PluginServiceCatalog[DefinitionT, PluginT]:
    """
    Create a new catalog for a plugin collection service.
    """
    # @todo Sort items here, or elsewhere?
    return FrozenDictCatalog[MachineName, ResolvableId[DefinitionT], PluginT](
        new, key=resolve_id
    )
