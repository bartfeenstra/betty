__lazy_modules__ = {"betty.services.plugin.discovery"}

import pytest

from betty.services.plugin.discovery import HasPluginDiscovery
from betty.services.plugin.instance.single import PluginInstanceService
from betty.test.plugin import (
    DummyPluginDefinition,
    DummyPluginManufacturer,
    DummyPluginWithLifeCycle,
    ManufacturableDummyPlugin,
)
from betty.test.services.plugin import DummyPluginServiceContainer


class TestPluginInstanceService:
    class _Owner(DummyPluginServiceContainer):
        my_first_service = PluginInstanceService(DummyPluginDefinition)

        def __init__(self, init_plugin: ManufacturableDummyPlugin):
            super().__init__(
                level=HasPluginDiscovery(
                    plugin_discoveries={
                        DummyPluginDefinition: [DummyPluginWithLifeCycle]
                    }
                )
            )
            type(self).my_first_service.add_init_plugins(self, init_plugin)

    @pytest.mark.parametrize(
        "init_plugin",
        [
            DummyPluginWithLifeCycle,
            DummyPluginWithLifeCycle.definition,
            DummyPluginManufacturer(DummyPluginWithLifeCycle),
        ],
    )
    async def test_new_service(self, init_plugin: ManufacturableDummyPlugin) -> None:
        owner = self._Owner(init_plugin)
        async with owner:
            plugin = await owner.my_first_service
            assert plugin.is_bootstrapped
        assert plugin.is_shutdown
