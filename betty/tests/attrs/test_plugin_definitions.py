__lazy_modules__ = {"betty.typing", "collections.abc"}

from collections.abc import Iterable
from typing import override

from betty.attrs.plugin_definitions import new_plugin_definition_datas_attr
from betty.datas.aggregate.record.object import Object, ObjectDefinition
from betty.datas.plugin.definition import (
    PluginDefinitionConfig,
    PluginDefinitionConfigDefinition,
)
from betty.freezers.attr import AttrFreezable
from betty.plugin import PluginDefinition, PluginTypeDefinition
from betty.test_utils.locale.localizable import dummy_countable_localizable
from betty.typing import Unreachable


@PluginTypeDefinition(
    "dummy-plugin",
    label="dummy plugin",
    label_plural="dummy plugin",
    label_countable=dummy_countable_localizable,
)
class _DummyPluginDefinition(PluginDefinition, ObjectDefinition):
    pass


@ObjectDefinition(label="-")
class _Owner(Object, AttrFreezable):
    @PluginDefinitionConfigDefinition(_DummyPluginDefinition)
    class _Item(PluginDefinitionConfig[_DummyPluginDefinition]):
        @override
        def new_definition(self) -> _DummyPluginDefinition:
            raise Unreachable

    def __init__(self, plugins: Iterable[_Item] = ()):
        super().__init__()
        self.plugins = plugins

    plugins = new_plugin_definition_datas_attr(_DummyPluginDefinition, _Item)


def test_new_plugin_definition_datas_attr__key() -> None:
    plugin_id = "my-first-plugin"
    item = _Owner._Item(id=plugin_id)
    owner = _Owner()
    owner.plugins.add(item)
    assert owner.plugins[plugin_id] is item


def test_new_plugin_definition_datas_attr__load_minimal() -> None:
    _Owner.definition.porter.load({})


def test_new_plugin_definition_datas_attr__load() -> None:
    plugin_id = "my-first-plugin"
    owner = _Owner.definition.porter.load({"plugins": {plugin_id: {}}})
    assert owner.plugins[plugin_id].id == plugin_id


def test_new_plugin_definition_datas_attr__dump_minimal() -> None:
    assert _Owner.definition.porter.dump(_Owner()) == {}


def test_new_plugin_definition_datas_attr__dump() -> None:
    plugin_id = "my-first-plugin"
    item = _Owner._Item(id=plugin_id)
    assert _Owner.definition.porter.dump(_Owner([item])) == {"plugins": {plugin_id: {}}}
