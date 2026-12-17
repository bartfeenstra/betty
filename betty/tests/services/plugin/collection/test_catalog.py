__lazy_modules__ = {
    "betty.definition.id",
    "betty.machine_name",
    "betty.services.plugin.discovery",
}

from typing import override

from betty.definition import ResolvableDefinition, resolve_definition
from betty.definition.id import resolve_id
from betty.machine_name import MachineName
from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.collection.catalog import CatalogPluginServiceManager
from betty.services.plugin.discovery import HasPluginDiscovery
from betty.test.plugin import (
    DummyPluginDefinition,
    DummyPluginOne,
    DummyPluginThree,
    DummyPluginTwo,
)
from betty.test.services.plugin import DummyPluginServiceContainer


class _CatalogPluginServiceManagerTestSut(
    CatalogPluginServiceManager[
        PluginServiceContainer,
        DummyPluginDefinition,
        DummyPluginDefinition,
        ResolvableDefinition[DummyPluginDefinition],
    ]
):
    def __init__(self):
        super().__init__(DummyPluginDefinition)

    @override
    def new_service_item(
        self,
        owner: PluginServiceContainer,
        plugin: ResolvableDefinition[DummyPluginDefinition],
        /,
    ) -> DummyPluginDefinition:
        return resolve_definition(plugin)

    @override
    def resolve_init_plugin_id(
        self, plugin: ResolvableDefinition[DummyPluginDefinition], /
    ) -> MachineName:
        return resolve_id(plugin)


class TestCatalogPluginServiceManager:
    async def test_new_service(self) -> None:
        owner = _CatalogPluginServiceManagerTestOwner()
        async with owner:
            assert owner.my_first_service[DummyPluginOne] is DummyPluginOne.definition


class _CatalogPluginServiceManagerTestOwner(DummyPluginServiceContainer):
    my_first_service = _CatalogPluginServiceManagerTestSut()

    def __init__(self):
        super().__init__(
            level=HasPluginDiscovery(
                plugin_discoveries={
                    DummyPluginDefinition: [
                        DummyPluginOne,
                        DummyPluginTwo,
                        DummyPluginThree,
                    ]
                }
            )
        )
        type(self).my_first_service.add_init_plugins(
            self, DummyPluginThree, DummyPluginTwo, DummyPluginOne
        )
