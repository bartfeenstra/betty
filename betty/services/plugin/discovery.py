"""
Plugin discovery services.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.definition.id", "importlib"}

from importlib import metadata
from typing import TYPE_CHECKING, Any, override

from betty.collections.catalog.dict import FrozenDictCatalog
from betty.collections.mapping.dict import empty_frozen_dict
from betty.definition.id import resolve_id
from betty.machine_name import MachineName
from betty.plugin import PluginDefinition
from betty.service import ServiceLevel
from betty.services.simple import service

if TYPE_CHECKING:
    from collections.abc import Mapping

    from betty.definition.discover import Discovery
    from betty.plugin.repo import PluginRepository

type PluginDiscoveries = Mapping[type[PluginDefinition], Discovery[PluginDefinition]]


class HasPluginDiscovery(ServiceLevel):
    """
    A service level that can discover plugins.
    """

    def __init__(
        self,
        *args: Any,
        plugin_discoveries: PluginDiscoveries = empty_frozen_dict,
        upstream: ServiceLevel | None = None,
        **kwargs: Any,
    ):
        super().__init__(*args, upstream=upstream, **kwargs)
        self._plugin_discoveries = plugin_discoveries

    @service
    def plugins(self) -> _PluginRepositories:
        """
        The available plugin types and plugins.
        """
        from betty.plugin.repo import PluginRepository

        plugin_types = [
            entry_point.load()
            for entry_point in metadata.entry_points(group="betty.plugin")
        ]
        plugin_types.extend(self._plugin_discoveries)
        return _PluginRepositories(
            {
                plugin_type.definition.id: PluginRepository(
                    self,
                    plugin_type,
                    discovery=self._plugin_discoveries.get(plugin_type, None),
                )
                for plugin_type in plugin_types
            },
            key=resolve_id,
        )


class _PluginRepositories(
    FrozenDictCatalog[
        MachineName, type[PluginDefinition] | MachineName | str, "PluginRepository"
    ]
):
    @override
    def __getitem__[DefinitionT: PluginDefinition = PluginDefinition](
        self, key: type[DefinitionT] | MachineName | str
    ) -> PluginRepository[DefinitionT]:
        return super().__getitem__(key)  # ty:ignore[invalid-return-type]
