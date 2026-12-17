__lazy_modules__ = {"betty.services.plugin.discovery"}

from betty.services.plugin.definition.single import PluginDefinitionService
from betty.services.plugin.discovery import HasPluginDiscovery
from betty.test.plugin import DummyPluginDefinition, DummyPluginOne
from betty.test.services.plugin import DummyPluginServiceContainer


class TestPluginDefinitionService:
    class _Owner(DummyPluginServiceContainer):
        my_first_service = PluginDefinitionService(DummyPluginDefinition)

        def __init__(self):
            super().__init__(
                level=HasPluginDiscovery(
                    plugin_discoveries={DummyPluginDefinition: [DummyPluginOne]}
                )
            )
            type(self).my_first_service.add_init_plugins(self, DummyPluginOne)

    async def test_new_service(self) -> None:
        owner = self._Owner()
        async with owner:
            assert owner.my_first_service is DummyPluginOne.definition
