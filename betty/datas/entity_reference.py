"""
Entity references.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.definition.id", "betty.entity"}

from typing import TYPE_CHECKING, final

from betty.attrs.machine_name import new_machine_name_attr
from betty.datas.aggregate.record.object import Object, ObjectDefinition
from betty.definition.id import resolve_id
from betty.entity import Entity, EntityDefinition
from betty.freezers.init import FrozenOnInit
from betty.localizables.gettext import _
from betty.sample import Sample

if TYPE_CHECKING:
    from betty.definition.id import ResolvableId


@final
@ObjectDefinition(
    label=_("Entity reference"),
    samples=(Sample(lambda: EntityReference("person", "123"), label="Default"),),
)
class EntityReference[EntityT: Entity = Entity](Object, FrozenOnInit):
    """
    A reference to an entity of any type.

    .. data:: betty.datas.entity_reference:EntityReference
    """

    type = new_machine_name_attr(label=_("Entity type"))
    """
    The type of the referenced entity. 
    """

    id = new_machine_name_attr(label=_("Entity ID"))
    """
    The ID of the referenced entity.
    """

    def __init__(
        self,
        /,
        type: ResolvableId[EntityDefinition[EntityT]],  # noqa: A002
        id: str,  # noqa: A002
    ):
        super().__init__()
        self.type = resolve_id(type)
        self.id = id
