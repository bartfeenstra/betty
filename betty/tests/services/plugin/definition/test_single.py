from betty.services.plugin.definition.single import PluginDefinitionService
from betty.test_utils.plugin import DummyPluginDefinition, DummyPluginOne
from betty.test_utils.services.plugin import DummyPluginServiceContainer
from betty.tests.services.test_plugin import PluginServiceManagerTestBase


class TestPluginDefinitionService(PluginServiceManagerTestBase):
    class _Owner(DummyPluginServiceContainer):
        my_first_service = PluginDefinitionService(DummyPluginDefinition)

        def __init__(self):
            super().__init__(level=TestPluginDefinitionService._services)
            type(self).my_first_service.add_init_plugins(self, DummyPluginOne)

    async def test_new_service(self) -> None:
        owner = self._Owner()
        async with owner:
            assert owner.my_first_service is DummyPluginOne.definition
