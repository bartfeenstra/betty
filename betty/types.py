"""
Type definitions.
"""

from __future__ import annotations

__lazy_modules__ = {"typing"}

import builtins
import sys
from typing import Final, Protocol, final

from betty.collections.mapping.dict import FrozenDict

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


@final
class Arg0Callable[Arg0T, **P, ReturnT](Protocol):
    """
    A callable with a given first argument.
    """

    async def __call__(  # noqa: D102
        self, arg0: Arg0T, *args: P.args, **kwargs: P.kwargs
    ) -> ReturnT:
        pass
