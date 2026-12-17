__lazy_modules__ = {
    "betty.definition",
    "betty.services.plugin.discovery",
    "betty.typing",
}

from collections.abc import Sequence
from typing import override

import pytest

from betty.definition import ResolvableDefinition
from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.definition.collection import (
    CollectionPluginDefinitionServiceManager,
)
from betty.services.plugin.discovery import HasPluginDiscovery
from betty.test.plugin import DummyPluginDefinition, DummyPluginWithLifeCycle
from betty.test.services.plugin import DummyPluginServiceContainer
from betty.typing import Unreachable


class _CollectionPluginDefinitionServiceManagerTestSut(
    CollectionPluginDefinitionServiceManager[
        PluginServiceContainer,
        DummyPluginDefinition,
        Sequence[DummyPluginDefinition],
    ]
):
    @override
    def new_service(
        self, owner: PluginServiceContainer, /
    ) -> Sequence[DummyPluginDefinition]:
        raise Unreachable


class TestCollectionPluginDefinitionServiceManager:
    class _Owner(DummyPluginServiceContainer):
        my_first_service = _CollectionPluginDefinitionServiceManagerTestSut(
            DummyPluginDefinition
        )

    @pytest.mark.parametrize(
        "init_plugin",
        [
            DummyPluginWithLifeCycle,
            DummyPluginWithLifeCycle.definition,
        ],
    )
    async def test_new_service_item(
        self, init_plugin: ResolvableDefinition[DummyPluginDefinition]
    ) -> None:
        owner = self._Owner(
            level=HasPluginDiscovery(plugin_discoveries={DummyPluginDefinition: []})
        )
        async with owner:
            assert (
                self._Owner.my_first_service.new_service_item(owner, init_plugin)
                is DummyPluginWithLifeCycle.definition
            )
