"""
Attributes with default values.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.classtools.init",
    "betty.data",
    "betty.datas.aggregate.record",
    "betty.porters.omit_field",
    "inspect",
}

from inspect import signature
from typing import TYPE_CHECKING, final, override

from betty.attrs.proxy import ProxyAttr
from betty.classtools.init import Init
from betty.data import DataDefinition
from betty.datas.aggregate.record import FieldDefinition
from betty.porters.omit_field import OmitFieldPorter

if TYPE_CHECKING:
    from collections.abc import Callable

    from betty.attr import Attr


class DefaultAttr[
    OwnerT: Init,
    GetT,
    SetT,
    DefinitionT: DataDefinition = DataDefinition,
](ProxyAttr[OwnerT, GetT, SetT, DefinitionT]):
    """
    An attribute with a default value.
    """

    def __init__(
        self,
        proxied: Attr[OwnerT, GetT, SetT, DefinitionT],
        default: Callable[[], SetT] | Callable[[OwnerT], SetT],
        /,
    ):
        super().__init__(
            FieldDefinition(
                proxied.field.data,
                label=proxied.field.label,
                description=proxied.field.description,
                optional=True,
                porter=OmitFieldPorter[OwnerT, GetT].new(
                    lambda owner, field, data: (
                        data == self.normalize(owner, self.__default(owner))
                    )
                ),
            ),
            proxied=proxied,
        )
        self.__default: Callable[[OwnerT], SetT] = (
            default if len(signature(default).parameters) == 1 else lambda _: default()  # ty:ignore[invalid-assignment, missing-argument]
        )

    @final
    @override
    def pre_init_owner(self, owner: OwnerT, /) -> None:
        super().pre_init_owner(owner)
        self.set(owner, self.__default(owner))
