from __future__ import annotations

__lazy_modules__ = {
    "betty.datas.plugin.definition.role",
    "betty.test_utils.locale.localizable",
}

from betty.datas.plugin.definition.role import RoleDefinitionConfig
from betty.test_utils.locale.localizable import dummy_countable_localizable


class TestRoleDefinitionConfig:
    def test_new_definition__minimal(self) -> None:
        plugin_id = "my-first-role"
        label = "My First Label"
        label_plural = "My First Labels"
        sut = RoleDefinitionConfig(
            id=plugin_id,
            label=label,
            label_plural=label_plural,
            label_countable=dummy_countable_localizable,
        )
        plugin = sut.new_definition()
        assert plugin.id == plugin_id
        assert plugin.label == label
        assert plugin.label_plural == label_plural
        assert plugin.label_countable == dummy_countable_localizable

    def test_new_definition__full(self) -> None:
        description = "My First Description"
        sut = RoleDefinitionConfig(
            id="my-first-role",
            label="-",
            label_plural="-",
            label_countable=dummy_countable_localizable,
            description=description,
        )
        plugin = sut.new_definition()
        assert plugin.description == description
