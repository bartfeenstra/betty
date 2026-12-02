from __future__ import annotations

__lazy_modules__ = {
    "betty.services.plugin.discovery",
    "betty.test_utils.plugin",
    "pytest",
}

import pytest

from betty.services.plugin.discovery import HasPluginDiscovery
from betty.test_utils.plugin import DummyPluginDefinition, DummyPluginOne


class TestHasPluginDiscovery:
    def test_plugins__with_plugin_type_not_found(self) -> None:
        sut = HasPluginDiscovery()
        with pytest.raises(KeyError):
            sut.plugins[DummyPluginDefinition]

    async def test_plugins__with_plugin_definition_cls(self) -> None:
        sut = HasPluginDiscovery(
            plugin_discoveries={DummyPluginDefinition: [DummyPluginOne]}
        )
        assert list(await sut.plugins[DummyPluginDefinition].ids())

    async def test_plugins__with_machine_name(self) -> None:
        sut = HasPluginDiscovery(
            plugin_discoveries={DummyPluginDefinition: [DummyPluginOne]}
        )
        assert list(await sut.plugins[DummyPluginDefinition.definition.id].ids())

    async def test_plugins__with_str(self) -> None:
        sut = HasPluginDiscovery(
            plugin_discoveries={DummyPluginDefinition: [DummyPluginOne]}
        )
        assert list(await sut.plugins[str(DummyPluginDefinition.definition.id)].ids())
