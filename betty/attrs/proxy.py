"""
Proxy properties.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.classtools.init", "betty.data"}

from typing import TYPE_CHECKING, Any, override

from betty.attr import Attr
from betty.classtools.init import Init
from betty.data import DataDefinition
from betty.props.proxy import ProxyProp

if TYPE_CHECKING:
    from betty.datas.aggregate.record import ResolvableFieldDefinition


class ProxyAttr[OwnerT: Init, GetT, SetT, DefinitionT: DataDefinition](
    ProxyProp[OwnerT, GetT, SetT], Attr[OwnerT, GetT, SetT, DefinitionT]
):
    """
    An attribute that proxies another attribute.
    """

    def __init__(
        self,
        field: ResolvableFieldDefinition[OwnerT, GetT, DefinitionT] | None = None,
        *args: Any,
        proxied: Attr[OwnerT, GetT, SetT, DefinitionT],
        **kwargs: Any,
    ):
        super().__init__(
            proxied.field if field is None else field, *args, proxied=proxied, **kwargs
        )
        self._proxied_field = proxied.field
        self.__proxied_attr = proxied

    @override
    def normalize(self, owner: OwnerT, value: SetT, /) -> GetT:
        return self.__proxied_attr.normalize(owner, value)
