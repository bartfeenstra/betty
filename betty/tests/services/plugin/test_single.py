__lazy_modules__ = {
    "betty.definition.id",
    "betty.machine_name",
    "betty.requirements.service",
    "betty.typing",
    "pytest",
}

from typing import override

import pytest

from betty.definition import ResolvableDefinition
from betty.definition.id import resolve_id
from betty.machine_name import MachineName
from betty.requirements.service import UnmetServiceRequirement
from betty.service import ServiceLevel
from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.single import SinglePluginServiceManager
from betty.test_utils.plugin import (
    DummyPluginDefinition,
    DummyPluginOne,
    DummyPluginTwo,
)
from betty.typing import Unreachable


class _SinglePluginServiceManagerTestSut(
    SinglePluginServiceManager[
        PluginServiceContainer,
        DummyPluginDefinition,
        DummyPluginDefinition,
        ResolvableDefinition[DummyPluginDefinition],
    ]
):
    def __init__(self):
        super().__init__(DummyPluginDefinition)

    @override
    def new_service(self, owner: PluginServiceContainer, /) -> DummyPluginDefinition:
        raise Unreachable

    @override
    def resolve_init_plugin_id(
        self,
        plugin: ResolvableDefinition[DummyPluginDefinition],
        /,
    ) -> MachineName:
        return resolve_id(plugin)


class _SinglePluginServiceManagerTestOwner(PluginServiceContainer):
    level = ServiceLevel()
    levels = (level,)
    my_first_service = _SinglePluginServiceManagerTestSut()


class TestSinglePluginServiceManager:
    async def test_prepare_plugins__without_plugins(self) -> None:
        with pytest.raises(UnmetServiceRequirement):
            await _SinglePluginServiceManagerTestOwner.my_first_service.prepare_plugins(
                _SinglePluginServiceManagerTestOwner()
            )

    async def test_prepare_plugins__with_one_plugin(self) -> None:
        assert list(
            await _SinglePluginServiceManagerTestOwner.my_first_service.prepare_plugins(
                _SinglePluginServiceManagerTestOwner(),
                DummyPluginOne,
            )
        ) == [DummyPluginOne]

    async def test_prepare_plugins__with_one_plugin_with_duplicates(self) -> None:
        assert list(
            await _SinglePluginServiceManagerTestOwner.my_first_service.prepare_plugins(
                _SinglePluginServiceManagerTestOwner(),
                DummyPluginOne,
                DummyPluginOne.definition,
            )
        ) == [DummyPluginOne.definition]

    async def test_prepare_plugins__with_multiple_plugins(self) -> None:
        with pytest.raises(UnmetServiceRequirement):
            await _SinglePluginServiceManagerTestOwner.my_first_service.prepare_plugins(
                _SinglePluginServiceManagerTestOwner(),
                DummyPluginOne,
                DummyPluginTwo,
            )
