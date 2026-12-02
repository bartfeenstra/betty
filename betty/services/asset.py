"""
Asset services.
"""

from __future__ import annotations

from typing import final

from betty.asset import AssetDirectoryDefinition, AssetRepository, StaticAssetRepository
from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.definition.collection.catalog import PluginDefinitionsService
from betty.services.plugin.discovery import HasPluginDiscovery
from betty.services.simple import service


class HasAssets(HasPluginDiscovery, PluginServiceContainer):
    """
    Expose assets from a variety of directories.
    """

    asset_directories = PluginDefinitionsService(AssetDirectoryDefinition)
    """
    The available asset directories.
    """

    @final
    @service
    def assets(self) -> AssetRepository:
        """
        The asset repository.
        """
        return StaticAssetRepository(
            *(asset.assets for asset in self.asset_directories)
        )
