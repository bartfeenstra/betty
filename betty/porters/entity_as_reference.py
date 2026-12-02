"""
Port entities as entity references.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.entity"}

from typing import final, override

from betty.datas.entity_reference import EntityReference
from betty.entity import Entity
from betty.portable import PortableData, Porter


@final
class EntityAsReferencePorter[AssociateT: Entity](
    Porter[AssociateT | EntityReference[AssociateT]]
):
    """
    Port entities as entity references.
    """

    @override
    def load(self, data: PortableData, /) -> EntityReference[AssociateT]:
        return EntityReference.definition.porter.load(data)

    @override
    @classmethod
    def dump(cls, data: AssociateT | EntityReference[AssociateT], /) -> PortableData:
        assert isinstance(data, Entity), (
            "Entity resolvers must be resolved before they can be ported."
        )
        return EntityReference.definition.porter.dump(
            EntityReference[AssociateT](data.definition, data.id)
        )
