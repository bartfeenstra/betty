"""
Attributes that store data in owner instance attributes.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.classtools.init",
    "betty.datas.aggregate.collection",
    "collections.abc",
}

from collections.abc import Callable, Collection, Iterable
from typing import TYPE_CHECKING, Any, Final, final, override

from betty.attrs.common import CommonAttr, OptionableCommonAttr
from betty.attrs.default import DefaultAttr
from betty.attrs.optional import OptionalAttr
from betty.attrs.proxy import ProxyAttr
from betty.classtools.init import Init
from betty.classtools.store import StoreClassVar
from betty.data import DataDefinition
from betty.datas.aggregate.collection import (
    CollectionDefinition,
    MutableCollectionDefinition,
)
from betty.frozen import FreezableClassVar, freeze, is_frozen
from betty.props.setter import SetterProp

if TYPE_CHECKING:
    from betty.datas.aggregate.record import ResolvableFieldDefinition


class __Owner[
    OwnerT: Init,
    GetT,
    SetT,
    DefinitionT: DataDefinition = DataDefinition,
](
    FreezableClassVar[OwnerT],
    StoreClassVar[OwnerT, GetT],
    CommonAttr[OwnerT, GetT, SetT, DefinitionT],
):
    def __init__(
        self,
        field: ResolvableFieldDefinition[OwnerT, GetT, DefinitionT],
        *args: Any,
        frozen: bool = False,
        **kwargs: Any,
    ):
        super().__init__(field, *args, **kwargs)
        self.__frozen: Final[bool] = frozen

    @final
    @override
    def post_init_owner(self, owner: OwnerT, /) -> None:
        if self.__frozen:
            freeze(self.get(owner))

    @final
    def _is_mutable(self, owner: OwnerT, /) -> bool:
        return self.__frozen and not owner.is_initialized or not is_frozen(owner)

    @final
    @override
    def is_settable(self, owner: OwnerT, /) -> bool:
        return self._is_mutable(owner)

    @final
    @override
    def is_deletable(self, owner: OwnerT, /) -> bool:
        return self._is_mutable(owner)

    @final
    @override
    def freeze(self, owner: OwnerT, /) -> None:
        freeze(self.get(owner))


class _Owner[
    OwnerT: Init,
    GetT,
    SetT,
    DefinitionT: DataDefinition = DataDefinition,
](
    __Owner[OwnerT, GetT, SetT, DefinitionT],
    OptionableCommonAttr[OwnerT, GetT, SetT, DefinitionT],
):
    @final
    @override
    def default(
        self, default: Callable[[], SetT] | Callable[[OwnerT], SetT], /
    ) -> OptionableCommonAttr[OwnerT, GetT, SetT, DefinitionT]:
        return _Default[OwnerT, GetT, SetT, DefinitionT](self, default)

    @final
    @override
    def setter[SetterSetT](
        self,
        setter: Callable[[SetterSetT], SetT] | Callable[[OwnerT, SetterSetT], SetT],
        /,
    ) -> OptionableCommonAttr[OwnerT, GetT, SetterSetT, DefinitionT]:
        return _Setter[OwnerT, GetT, SetterSetT, DefinitionT](setter, proxied=self)

    @final
    @override
    @property
    def optional(
        self,
    ) -> OptionableCommonAttr[OwnerT, GetT | None, SetT | None]:
        return _Optional(self)


class _Default[
    OwnerT: Init,
    GetT,
    SetT,
    DefinitionT: DataDefinition = DataDefinition,
](
    DefaultAttr[OwnerT, GetT, SetT, DefinitionT],
    _Owner[OwnerT, GetT, SetT, DefinitionT],
):
    pass


class _Optional[OwnerT: Init, GetT, SetT](
    OptionalAttr[OwnerT, GetT, SetT],
    _Owner[OwnerT, GetT | None, SetT | None, DataDefinition[GetT | None]],
):
    pass


class _Setter[
    OwnerT: Init,
    GetT,
    SetT,
    DefinitionT: DataDefinition = DataDefinition,
](
    SetterProp[OwnerT, GetT, SetT],
    ProxyAttr[OwnerT, GetT, SetT, DefinitionT],
    _Owner[OwnerT, GetT, SetT, DefinitionT],
):
    pass


@final
class OwnerAttr[OwnerT: Init, T, DefinitionT: DataDefinition = DataDefinition](
    _Owner[OwnerT, T, T, DefinitionT]
):
    """
    An object attribute that stores its data on owner instances.
    """

    @final
    @override
    def get(self, owner: OwnerT, /) -> T:
        return self._store.get(owner)

    @override
    def set(self, owner: OwnerT, value: T, /) -> None:
        self.assert_settable(owner)
        self._store.set(owner, value)


class _CollectionOwner[
    OwnerT: Init,
    GetT,
    SetT,
    DefinitionT: DataDefinition = DataDefinition,
](
    __Owner[OwnerT, GetT, SetT, DefinitionT],
    CommonAttr[OwnerT, GetT, SetT, DefinitionT],
):
    @final
    @override
    def default(
        self, default: Callable[[], SetT] | Callable[[OwnerT], SetT], /
    ) -> CommonAttr[OwnerT, GetT, SetT, DefinitionT]:
        return _CollectionDefault[OwnerT, GetT, SetT, DefinitionT](self, default)

    @final
    @override
    def setter[SetterSetT](
        self,
        setter: Callable[[SetterSetT], SetT] | Callable[[OwnerT, SetterSetT], SetT],
        /,
    ) -> CommonAttr[OwnerT, GetT, SetterSetT, DefinitionT]:
        return _CollectionSetter[OwnerT, GetT, SetterSetT, DefinitionT](
            setter, proxied=self
        )


class _CollectionDefault[
    OwnerT: Init,
    GetT,
    SetT,
    DefinitionT: DataDefinition = DataDefinition,
](
    DefaultAttr[OwnerT, GetT, SetT, DefinitionT],
    _CollectionOwner[OwnerT, GetT, SetT, DefinitionT],
):
    pass


class _CollectionSetter[
    OwnerT: Init,
    GetT,
    SetT,
    DefinitionT: DataDefinition = DataDefinition,
](
    SetterProp[OwnerT, GetT, SetT],
    ProxyAttr[OwnerT, GetT, SetT, DefinitionT],
    _CollectionOwner[OwnerT, GetT, SetT, DefinitionT],
):
    pass


@final
class CollectionOwnerAttr[
    OwnerT: Init,
    GetT: Collection[Any],
    SetT: Iterable,
    DefinitionT: CollectionDefinition = CollectionDefinition,
](_CollectionOwner[OwnerT, GetT, SetT, DefinitionT]):
    """
    An object attribute that stores its collection of data on owner instances.
    """

    @override
    def pre_init_owner(self, owner: OwnerT, /) -> None:
        super().pre_init_owner(owner)
        self._store.set(owner, self.field.data.new())

    @override
    def normalize(self, owner: OwnerT, value: SetT, /) -> GetT:
        return self.field.data.new(value)

    @override
    def get(self, owner: OwnerT, /) -> GetT:
        return self._store.get(owner)

    @override
    def set(self, owner: OwnerT, value: SetT, /) -> None:
        self.assert_settable(owner)
        if isinstance(self.field.data, MutableCollectionDefinition):
            self.field.data.replace(self.get(owner), value)
        else:
            self._store.set(owner, self.field.data.new(value))
