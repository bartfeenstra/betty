"""
Type definitions.
"""

from __future__ import annotations

__lazy_modules__ = {"typing"}

import builtins
import sys
from typing import Final, Protocol, runtime_checkable

from betty.collections.mapping.dict import FrozenDict
from betty.typing import Unreachable

# The following types, type aliases, and functions work over concrete Python types that are:
# - runtime-checkable
# - disjoint
runtime_checkable_sequence_types: Final[tuple[type, ...]] = (list, tuple)
_common_runtime_checkable_mapping_types = (dict, FrozenDict)
if sys.version_info >= (3, 15):
    runtime_checkable_mapping_types: Final[tuple[type, ...]] = (
        *_common_runtime_checkable_mapping_types,
        builtins.frozendict,
    )
else:
    runtime_checkable_mapping_types: Final[tuple[type, ...]] = (
        _common_runtime_checkable_mapping_types
    )
type RuntimeCheckableImmutableSequence[ValueT] = tuple[ValueT, ...]
type RuntimeCheckableMutableSequence[ValueT] = list[ValueT]
type RuntimeCheckableSequence[ValueT] = (
    RuntimeCheckableImmutableSequence[ValueT] | RuntimeCheckableMutableSequence[ValueT]
)
type _CommonRuntimeCheckableImmutableMapping[KeyT, ValueT] = FrozenDict[
    KeyT, ValueT, ValueT
]
if sys.version_info >= (3, 15):
    type RuntimeCheckableImmutableMapping[KeyT, ValueT] = (
        _CommonRuntimeCheckableImmutableMapping[KeyT, ValueT]
        | builtins.frozendict[KeyT, ValueT]
    )
else:
    type RuntimeCheckableImmutableMapping[KeyT, ValueT] = (
        _CommonRuntimeCheckableImmutableMapping[KeyT, ValueT]
    )
type RuntimeCheckableMutableMapping[KeyT, ValueT] = dict[KeyT, ValueT]
type RuntimeCheckableMapping[KeyT, ValueT] = (
    RuntimeCheckableImmutableMapping[KeyT, ValueT]
    | RuntimeCheckableMutableMapping[KeyT, ValueT]
)


# @todo
@runtime_checkable
class DunderGet[OwnerT, GetT](Protocol):
    """
    A descriptor object that implements ``__get__()``.
    """

    def __get__(
        self, instance: OwnerT | None, owner: type[OwnerT] | None = None, /
    ) -> GetT:
        raise Unreachable
