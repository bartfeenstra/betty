__lazy_modules__ = {"betty.definition", "betty.services.plugin.discovery"}

from betty.definition import ResolvableDefinition
from betty.services.plugin.definition.collection.catalog import PluginDefinitionsService
from betty.services.plugin.discovery import HasPluginDiscovery
from betty.test.plugin import (
    DummyPluginDefinition,
    DummyPluginOne,
    DummyPluginThree,
    DummyPluginTwo,
)
from betty.test.services.plugin import DummyPluginServiceContainer


class TestPluginDefinitionsService:
    class _Owner(DummyPluginServiceContainer):
        my_first_service = PluginDefinitionsService(DummyPluginDefinition)

        def __init__(self, *init_plugins: ResolvableDefinition[DummyPluginDefinition]):
            super().__init__(
                level=HasPluginDiscovery(
                    plugin_discoveries={
                        DummyPluginDefinition: [DummyPluginOne, DummyPluginTwo]
                    }
                )
            )
            type(self).my_first_service.add_init_plugins(self, *init_plugins)

    async def test_new_service__without_plugin_definitions(self) -> None:
        owner = self._Owner()
        async with owner:
            assert not owner.my_first_service

    async def test_new_service__with_plugin_definitions(self) -> None:
        owner = self._Owner(DummyPluginOne, DummyPluginTwo)
        async with owner:
            assert DummyPluginOne in owner.my_first_service
            assert DummyPluginTwo in owner.my_first_service
            assert DummyPluginThree not in owner.my_first_service
