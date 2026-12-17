__lazy_modules__ = {
    "betty.plugin.factory",
    "betty.requirements.service",
    "betty.typing",
}

from typing import Final, override

import pytest

from betty.plugin.factory import ManufacturablePlugin
from betty.requirements.service import UnmetServiceRequirement
from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.discovery import HasPluginDiscovery
from betty.services.plugin.instance import PluginInstanceServiceManager
from betty.test.plugin import (
    DummyPlugin,
    DummyPluginDefinition,
    DummyPluginManufacturer,
    DummyPluginOne,
    DummyPluginThree,
    DummyPluginTwo,
    DummyPluginWithLifeCycle,
)
from betty.test.services.plugin import DummyPluginServiceContainer
from betty.typing import Unreachable


class _PluginInstanceServiceManagerTestSut(
    PluginInstanceServiceManager[
        PluginServiceContainer,
        DummyPluginDefinition,
        DummyPlugin,
        DummyPluginManufacturer,
        DummyPlugin,
    ]
):
    def __init__(self):
        super().__init__(DummyPluginDefinition)

    @override
    def new_service(self, owner: PluginServiceContainer, /) -> DummyPlugin:
        raise Unreachable


class _PluginInstanceServiceManagerTestOwner(DummyPluginServiceContainer):
    my_first_service = _PluginInstanceServiceManagerTestSut()


class TestPluginInstanceServiceManager:
    _services: Final[HasPluginDiscovery] = HasPluginDiscovery(
        plugin_discoveries={
            DummyPluginDefinition: [DummyPluginOne, DummyPluginWithLifeCycle]
        }
    )

    @pytest.mark.parametrize(
        "item",
        [
            DummyPluginOne,
            DummyPluginOne.definition,
            DummyPluginManufacturer(DummyPluginOne),
        ],
    )
    async def test_new_plugin_instance_service_item(
        self, item: ManufacturablePlugin
    ) -> None:
        owner = _PluginInstanceServiceManagerTestOwner(level=self._services)
        async with owner:
            service_item = _PluginInstanceServiceManagerTestOwner.my_first_service.new_plugin_instance_service_item(
                owner, item
            )
            plugin = await service_item
            assert isinstance(plugin, DummyPluginOne)
            assert await service_item is plugin

    @pytest.mark.parametrize(
        "item",
        [
            DummyPluginWithLifeCycle,
            DummyPluginWithLifeCycle.definition,
            DummyPluginManufacturer(DummyPluginWithLifeCycle),
        ],
    )
    async def test_new_plugin_instance_service_item__with_life_cycle(
        self, item: ManufacturablePlugin
    ) -> None:
        owner = _PluginInstanceServiceManagerTestOwner(level=self._services)
        async with owner:
            service_item = _PluginInstanceServiceManagerTestOwner.my_first_service.new_plugin_instance_service_item(
                owner, item
            )
            plugin = await service_item
            assert isinstance(plugin, DummyPluginWithLifeCycle)
            assert await service_item is plugin
            assert plugin.is_bootstrapped
        assert plugin.is_shutdown

    async def test_prepare_plugins(self) -> None:
        manufacturer_one = DummyPluginManufacturer(DummyPluginOne)
        manufacturer_two = DummyPluginManufacturer(DummyPluginTwo)
        manufacturer_three = DummyPluginManufacturer(DummyPluginThree)
        assert list(
            await _PluginInstanceServiceManagerTestOwner.my_first_service.prepare_plugins(
                _PluginInstanceServiceManagerTestOwner(),
                DummyPluginOne,
                manufacturer_one,
                DummyPluginOne,
                DummyPluginTwo,
                manufacturer_two,
                manufacturer_three,
                DummyPluginThree,
            )
        ) == [manufacturer_one, manufacturer_two, manufacturer_three]

    async def test_prepare_plugins__with_duplicate_manufacturers(self) -> None:
        with pytest.raises(UnmetServiceRequirement):
            await (
                _PluginInstanceServiceManagerTestOwner.my_first_service.prepare_plugins(
                    _PluginInstanceServiceManagerTestOwner(),
                    DummyPluginManufacturer(DummyPluginOne),
                    DummyPluginManufacturer(DummyPluginOne),
                )
            )

    def test_resolve_init_plugin_id__with_plugin_id(self) -> None:
        assert (
            _PluginInstanceServiceManagerTestSut().resolve_init_plugin_id(
                DummyPluginOne
            )
            == DummyPluginOne.definition.id
        )

    def test_resolve_init_plugin_id__with_plugin_manufacturer(self) -> None:
        assert (
            _PluginInstanceServiceManagerTestSut().resolve_init_plugin_id(
                DummyPluginManufacturer(DummyPluginOne)
            )
            == DummyPluginOne.definition.id
        )
