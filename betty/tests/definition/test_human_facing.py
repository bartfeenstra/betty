from __future__ import annotations

__lazy_modules__ = {
    "betty.definition.human_facing",
    "betty.test_utils.locale.localizable",
}

from betty.definition.human_facing import (
    CountableHumanFacingDefinition,
    HumanFacingDefinition,
)
from betty.test_utils.locale.localizable import dummy_countable_localizable


class TestHumanFacingDefinition:
    def test_label(self) -> None:
        label = "Hello, world!"
        sut = HumanFacingDefinition(label=label)
        assert sut.label is label

    def test_description(self) -> None:
        description = "Hello, world!"
        sut = HumanFacingDefinition(description=description, label="-")
        assert sut.description is description


class TestCountableHumanFacingDefinition:
    def test_label_plural(self) -> None:
        label_plural = "Hello, worlds!"
        sut = CountableHumanFacingDefinition(
            label_plural=label_plural,
            label_countable=dummy_countable_localizable,
            label="-",
        )
        assert sut.label_plural is label_plural

    def test_label_countable(self) -> None:
        label_countable = dummy_countable_localizable
        sut = CountableHumanFacingDefinition(
            label_countable=label_countable,
            label_plural="-",
            label="-",
        )
        assert sut.label_countable is label_countable
