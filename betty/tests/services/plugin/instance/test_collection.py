__lazy_modules__ = {"betty.services.plugin.discovery", "betty.typing"}

from collections.abc import Sequence
from typing import override

import pytest

from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.discovery import HasPluginDiscovery
from betty.services.plugin.instance.collection import (
    CollectionPluginInstanceServiceManager,
)
from betty.test.plugin import (
    DummyPlugin,
    DummyPluginDefinition,
    DummyPluginManufacturer,
    DummyPluginWithLifeCycle,
    ManufacturableDummyPlugin,
)
from betty.test.services.plugin import DummyPluginServiceContainer
from betty.typing import Unreachable


class _CollectionPluginInstanceServiceManagerTestSut(
    CollectionPluginInstanceServiceManager[
        PluginServiceContainer,
        DummyPluginDefinition,
        Sequence[DummyPlugin],
        DummyPluginManufacturer,
        DummyPlugin,
    ]
):
    @override
    def new_service(self, owner: PluginServiceContainer, /) -> Sequence[DummyPlugin]:
        raise Unreachable


class TestCollectionPluginInstanceServiceManager:
    class _Owner(DummyPluginServiceContainer):
        my_first_service = _CollectionPluginInstanceServiceManagerTestSut(
            DummyPluginDefinition
        )

    @pytest.mark.parametrize(
        "init_plugin",
        [
            DummyPluginWithLifeCycle,
            DummyPluginWithLifeCycle.definition,
            DummyPluginManufacturer(DummyPluginWithLifeCycle),
        ],
    )
    async def test_new_service_item(
        self, init_plugin: ManufacturableDummyPlugin
    ) -> None:
        owner = self._Owner(
            level=HasPluginDiscovery(
                plugin_discoveries={DummyPluginDefinition: [DummyPluginWithLifeCycle]}
            )
        )
        async with owner:
            assert isinstance(
                await self._Owner.my_first_service.new_service_item(owner, init_plugin),
                DummyPluginWithLifeCycle,
            )
