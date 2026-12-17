__lazy_modules__ = {"betty.services.plugin.discovery"}

from betty.services.plugin.discovery import HasPluginDiscovery
from betty.services.plugin.instance.collection.catalog import PluginInstancesService
from betty.test.plugin import (
    DummyPluginDefinition,
    DummyPluginOne,
    DummyPluginThree,
    DummyPluginTwo,
    ManufacturableDummyPlugin,
)
from betty.test.services.plugin import DummyPluginServiceContainer


class TestPluginInstancesService:
    class _Owner(DummyPluginServiceContainer):
        my_first_service = PluginInstancesService(DummyPluginDefinition)

        def __init__(self, *init_plugins: ManufacturableDummyPlugin):
            super().__init__(
                level=HasPluginDiscovery(
                    plugin_discoveries={
                        DummyPluginDefinition: [DummyPluginOne, DummyPluginTwo]
                    }
                )
            )
            type(self).my_first_service.add_init_plugins(self, *init_plugins)

    async def test_new_service__without_plugins(self) -> None:
        owner = self._Owner()
        async with owner:
            assert not owner.my_first_service

    async def test_new_service__with_plugins(self) -> None:
        owner = self._Owner(DummyPluginOne, DummyPluginTwo)
        async with owner:
            assert DummyPluginOne in owner.my_first_service
            assert DummyPluginTwo in owner.my_first_service
            assert DummyPluginThree not in owner.my_first_service
