from betty.definition import ResolvableDefinition
from betty.service_level import HasServiceLevel
from betty.services.plugin import (
    HasPluginServices,
    ResolvableServiceLevelHasPluginServices,
)
from betty.services.plugin.collection.catalog import CatalogPluginServiceManager
from betty.test_utils.plugin import (
    DummyPluginDefinition,
    DummyPluginOne,
    DummyPluginThree,
    DummyPluginTwo,
)
from betty.tests.services.test_plugin import PluginServiceManagerTestBase


class _CatalogPluginServiceManagerTestSut(
    CatalogPluginServiceManager[
        ResolvableServiceLevelHasPluginServices,
        DummyPluginDefinition,
        DummyPluginDefinition,
        ResolvableDefinition[DummyPluginDefinition],
    ]
):
    def __init__(self):
        super().__init__(DummyPluginDefinition)


class TestCatalogPluginServiceManager(PluginServiceManagerTestBase):
    async def test_new_service(self) -> None:
        owner = _CatalogPluginServiceManagerTestOwner()
        async with owner:
            assert owner.my_first_service[DummyPluginOne] is DummyPluginOne.definition


class _CatalogPluginServiceManagerTestOwner(HasPluginServices, HasServiceLevel):
    my_first_service = _CatalogPluginServiceManagerTestSut()

    def __init__(self):
        super().__init__(services=TestCatalogPluginServiceManager._services)
        type(self).my_first_service.add_init_plugins(
            self, DummyPluginThree, DummyPluginTwo, DummyPluginOne
        )
