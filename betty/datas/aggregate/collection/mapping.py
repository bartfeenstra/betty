"""
Key-value mapping data types.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.assertions.mapping", "betty.data", "betty.porters.callback"}

from collections.abc import Mapping, MutableMapping
from typing import TYPE_CHECKING, Any, final, override

from betty.assertions.mapping import assert_mapping
from betty.data import DataDefinition, ResolvableDataDefinition, resolve_data_definition
from betty.datas.aggregate.collection import (
    CollectionDefinition,
    CollectionManufacturer,
    MutableCollectionDefinition,
)
from betty.porters.callback import CallbackPorter

if TYPE_CHECKING:
    from betty.localizer import AnyLocalizable
    from betty.portable import PortableData, Porter


class MappingDefinition[MappingT: Mapping[Any, Any], KeyT, ValueT](
    CollectionDefinition[MappingT, KeyT, Mapping[KeyT, ValueT]]
):
    """
    A key-value mapping data definition.
    """

    def __init__(
        self,
        *,
        key: ResolvableDataDefinition[DataDefinition[KeyT]],
        value: ResolvableDataDefinition[DataDefinition[ValueT]],
        label: AnyLocalizable,
        description: AnyLocalizable | None = None,
        manufacturer: CollectionManufacturer[MappingT, Mapping[KeyT, ValueT]]
        | None = None,
        porter: Porter[MappingT] | None = None,
    ):
        super().__init__(
            item=key,
            label=label,
            description=description,
            manufacturer=manufacturer,
            porter=CallbackPorter(self._load, self._dump) if porter is None else porter,
        )
        self._value = resolve_data_definition(value)

    def _load(self, portable: PortableData, /) -> MappingT:
        return self.new(
            assert_mapping(self._value.porter.load, self.item.porter.load)(portable)
        )

    def _dump(self, data: MappingT) -> PortableData:
        return {
            self._dump_key(key): self._value.porter.dump(item)
            for key, item in data.items()
        }

    def _dump_key(self, key: KeyT, /) -> str:
        dumped = self.item.porter.dump(key)
        assert isinstance(dumped, str)
        return dumped


class MutableMappingDefinition[MappingT: MutableMapping[Any, Any], KeyT, ValueT](
    MappingDefinition[MappingT, KeyT, ValueT],
    MutableCollectionDefinition[MappingT, KeyT, Mapping[KeyT, ValueT]],
):
    """
    A mutable key-value mapping data definition.
    """

    @final
    @override
    def clear(self, data: MappingT, /) -> None:
        data.clear()

    @final
    @override
    def replace(self, data: MappingT, values: Mapping[KeyT, ValueT], /) -> None:
        data.clear()
        data.update(values)
