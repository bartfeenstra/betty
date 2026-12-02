__lazy_modules__ = {
    "betty.definition.id",
    "betty.machine_name",
    "betty.services.plugin.discovery",
    "betty.typing",
}

from collections.abc import Sequence
from typing import override

from betty.definition import ResolvableDefinition
from betty.definition.id import resolve_id
from betty.definition.ordered import OrderedDefinition
from betty.machine_name import MachineName
from betty.plugin import PluginDefinition, PluginTypeDefinition
from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.collection import CollectionPluginServiceManager
from betty.services.plugin.discovery import HasPluginDiscovery
from betty.test_utils.locale.localizable import dummy_countable_localizable
from betty.test_utils.services.plugin import DummyPluginServiceContainer
from betty.tests.services.test_plugin import PluginServiceManagerTestBase
from betty.typing import Unreachable


@PluginTypeDefinition(
    "dummy-plugin",
    label="dummy plugin",
    label_plural="dummy plugin",
    label_countable=dummy_countable_localizable,
)
class _DummyOrderedPluginDefinition(OrderedDefinition, PluginDefinition):
    pass


class _CollectionPluginServiceManagerTestSut(
    CollectionPluginServiceManager[
        PluginServiceContainer,
        _DummyOrderedPluginDefinition,
        Sequence[_DummyOrderedPluginDefinition],
        _DummyOrderedPluginDefinition,
        ResolvableDefinition[_DummyOrderedPluginDefinition],
    ]
):
    def __init__(self):
        super().__init__(_DummyOrderedPluginDefinition)

    @override
    def new_service(
        self, owner: PluginServiceContainer, /
    ) -> Sequence[_DummyOrderedPluginDefinition]:
        raise Unreachable

    @override
    def new_service_item(
        self,
        owner: PluginServiceContainer,
        plugin: ResolvableDefinition[_DummyOrderedPluginDefinition],
        /,
    ) -> _DummyOrderedPluginDefinition:
        raise Unreachable

    @override
    def resolve_init_plugin_id(
        self,
        plugin: ResolvableDefinition[_DummyOrderedPluginDefinition],
        /,
    ) -> MachineName:
        return resolve_id(plugin)


class _CollectionPluginServiceManagerTestOwner(DummyPluginServiceContainer):
    my_first_service = _CollectionPluginServiceManagerTestSut()


class TestCollectionPluginServiceManager(PluginServiceManagerTestBase):
    async def test_prepare_plugins(self) -> None:
        before_center = _DummyOrderedPluginDefinition(
            "before-center", before={"center"}
        )
        center = _DummyOrderedPluginDefinition("center")
        after_center = _DummyOrderedPluginDefinition("after-center", after={"center"})
        after_center_2 = _DummyOrderedPluginDefinition(
            "after-center-2", after={"center"}
        )
        owner = _CollectionPluginServiceManagerTestOwner(
            level=HasPluginDiscovery(
                plugin_discoveries={
                    _DummyOrderedPluginDefinition: (
                        after_center_2,
                        after_center,
                        center,
                        before_center,
                    )
                }
            )
        )
        async with owner:
            assert list(
                await _CollectionPluginServiceManagerTestOwner.my_first_service.prepare_plugins(
                    owner,
                    after_center_2,
                    after_center,
                    center,
                    before_center,
                )
            ) == [
                before_center,
                center,
                after_center,
                after_center_2,
            ]
