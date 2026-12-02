"""
Multipe-types entity collections.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.entity", "betty.entity.collection.single", "collections"}

from collections import defaultdict
from typing import TYPE_CHECKING, Any, cast, override

from betty.entity import Entity, EntityDefinition
from betty.entity.collection import EntityCollection
from betty.entity.collection.single import SingleTypeEntityCollection

if TYPE_CHECKING:
    from collections.abc import Iterator, MutableMapping

    from betty.machine_name import ResolvableMachineName


class MultipleTypesEntityCollection[TargetT: Entity = Entity](
    EntityCollection[TargetT]
):
    """
    Collect entities of multiple types.
    """

    def __init__(self, *entities: TargetT):
        super().__init__()
        self._collections: MutableMapping[str, SingleTypeEntityCollection[TargetT]] = (
            defaultdict(SingleTypeEntityCollection)
        )
        self.add(*entities)

    def _get_collection[EntityT: Entity](
        self, entity_type: type[EntityT] | EntityDefinition | ResolvableMachineName, /
    ) -> SingleTypeEntityCollection[EntityT]:
        if isinstance(entity_type, EntityDefinition):
            entity_type = entity_type.id
        if isinstance(entity_type, type):
            entity_type = entity_type.definition.id
        return cast(SingleTypeEntityCollection[EntityT], self._collections[entity_type])

    def __getitem__[EntityT: Entity](
        self,
        key: type[EntityT] | EntityDefinition | ResolvableMachineName,
    ) -> SingleTypeEntityCollection[EntityT]:
        return self._get_collection(key)

    @override
    def __delitem__(self, key: TargetT) -> None:
        self.remove(key)

    @override
    def __iter__(self) -> Iterator[TargetT]:
        for collection in self._collections.values():
            yield from collection

    @override
    def __len__(self) -> int:
        return sum(map(len, self._collections.values()))

    @override
    def __contains__(self, value: Any) -> bool:
        if isinstance(value, Entity):
            return any(entity is value for entity in self)
        return False

    @override
    def add(self, *entities: TargetT) -> None:
        self.assert_not_frozen()
        added_entities = [*self._unknown(*entities)]
        for entity in added_entities:
            self[type(entity)].add(entity)
        if added_entities:
            self._on_add(*added_entities)

    @override
    def remove(self, *entities: TargetT) -> None:
        self.assert_not_frozen()
        removed_entities = [*self._known(*entities)]
        for entity in removed_entities:
            self[type(entity)].remove(entity)
        if removed_entities:
            self._on_remove(*removed_entities)

    @override
    def clear(self) -> None:
        self.assert_not_frozen()
        removed_entities = (*self,)
        for collection in self._collections.values():
            collection.clear()
        if removed_entities:
            self._on_remove(*removed_entities)

    @override
    def freeze(self) -> None:
        if self.is_frozen:
            return
        super().freeze()
        for collection in self._collections.values():
            collection.freeze()
