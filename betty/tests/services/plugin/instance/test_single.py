import pytest

from betty.services.plugin.instance.single import PluginInstanceService
from betty.test_utils.plugin import (
    DummyPluginDefinition,
    DummyPluginManufacturer,
    DummyPluginWithLifeCycle,
    ManufacturableDummyPlugin,
)
from betty.test_utils.services.plugin import DummyPluginServiceContainer
from betty.tests.services.test_plugin import PluginServiceManagerTestBase


class TestPluginInstanceService(PluginServiceManagerTestBase):
    class _Owner(DummyPluginServiceContainer):
        my_first_service = PluginInstanceService(DummyPluginDefinition)

        def __init__(self, init_plugin: ManufacturableDummyPlugin):
            super().__init__(level=TestPluginInstanceService._services)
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
