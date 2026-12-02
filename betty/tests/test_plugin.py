from __future__ import annotations

__lazy_modules__ = {
    "betty.discoverers.entry_point",
    "betty.plugin",
    "betty.test_utils.locale.localizable",
    "betty.typing",
}

from typing import TYPE_CHECKING

from betty.discoverers.entry_point import EntryPointDiscoverer
from betty.plugin import PluginDefinition, PluginTypeDefinition
from betty.test_utils.locale.localizable import dummy_countable_localizable
from betty.typing import Unreachable

if TYPE_CHECKING:
    from betty.service import ServiceLevel


class TestPluginTypeDefinition:
    def test_id(self) -> None:
        plugin_type_id = "my-first-plugin-type"
        sut = PluginTypeDefinition(
            plugin_type_id,
            label="-",
            label_plural="-",
            label_countable=dummy_countable_localizable,
        )
        assert sut.id == plugin_type_id

    def test_discovery__without_discovery(self) -> None:
        @PluginTypeDefinition(
            "-",
            label="-",
            label_plural="-",
            label_countable=dummy_countable_localizable,
        )
        class _PluginDefinition(PluginDefinition):
            pass

        assert isinstance(_PluginDefinition.definition.discovery, EntryPointDiscoverer)

    def test_discovery__with_discovery(self) -> None:
        discovery = lambda _: ()

        @PluginTypeDefinition(
            "-",
            label="-",
            label_plural="-",
            label_countable=dummy_countable_localizable,
            discovery=discovery,
        )
        class _PluginDefinition(PluginDefinition):
            pass

        assert _PluginDefinition.definition.discovery is discovery


class TestPluginDefinition:
    def test_id(self) -> None:
        id = "my-first-plugin"  # noqa: A001
        sut = PluginDefinition(id)
        assert sut.id == id

    def test_requires(self) -> None:
        def requirement(services: ServiceLevel, /) -> None:
            raise Unreachable

        requires = list(
            PluginDefinition("my-first-plugin-id", requires={requirement}).requires
        )
        assert len(requires) == 1
        assert requires[0] is requirement

    def test_auto(self) -> None:
        assert PluginDefinition("my-first-plugin-id", auto=True).auto
        assert not PluginDefinition("my-first-plugin-id", auto=False).auto
