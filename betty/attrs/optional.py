"""
Optional attributes.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.classtools.init",
    "betty.datas.aggregate.record",
    "betty.datas.optional",
    "betty.porters.omit_field",
}

from abc import abstractmethod
from typing import final, override

from betty.attr import Attr
from betty.attrs.proxy import ProxyAttr
from betty.classtools.init import Init
from betty.classtools.store import StoreClassVar
from betty.data import DataDefinition
from betty.datas.aggregate.record import FieldDefinition
from betty.datas.optional import OptionalDefinition
from betty.porters.omit_field import OmitFieldPorter


class OptionalAttr[OwnerT: Init, GetT, SetT](
    StoreClassVar[OwnerT, GetT | None],
    ProxyAttr[OwnerT, GetT | None, SetT | None, DataDefinition[GetT | None]],
):
    """
    Make another attribute optional, e.g. allow ``None``.
    """

    def __init__(self, proxied: Attr[OwnerT, GetT, SetT, DataDefinition[GetT]], /):
        super().__init__(
            FieldDefinition[OwnerT, GetT | None, DataDefinition[GetT | None]](
                OptionalDefinition(proxied.field.data),
                label=proxied.field.label,
                description=proxied.field.description,
                optional=True,
                porter=OmitFieldPorter.new(lambda data: data is None),
            ),
            proxied=proxied,
        )

    @override
    def pre_init_owner(self, owner: OwnerT, /) -> None:
        self._store.set(owner, None)

    @final
    @override
    def get(self, owner: OwnerT, /) -> GetT | None:
        if self._store.get(owner) is None:
            return None
        return super().get(owner)

    @final
    @override
    def set(self, owner: OwnerT, value: SetT | None, /) -> None:
        self.assert_settable(owner)
        if value is None:
            super().delete_owner(owner)
            self._store.set(owner, None)
        else:
            super().set(owner, value)

    @final
    @override
    def delete(self, owner: OwnerT, /) -> None:
        self.assert_deletable(owner)
        self.set(owner, None)


class OptionableAttr[OwnerT: Init, GetT, SetT, DefinitionT: DataDefinition](
    Attr[OwnerT, GetT, SetT, DefinitionT]
):
    """
    An attribute that can be made optional.
    """

    @property
    @abstractmethod
    def optional(self) -> Attr[OwnerT, GetT | None, SetT | None]:
        """
        Return a new attribute like this one, but that also allows ``None``.
        """
