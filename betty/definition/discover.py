"""
Discover definitions.
"""

from __future__ import annotations

__lazy_modules__ = {
    "asyncio",
    "betty.asyncio",
    "betty.definition",
    "betty.inspect",
    "betty.requirement",
    "betty.service",
    "betty.types",
    "collections.abc",
    "contextlib",
    "itertools",
}

from asyncio import gather
from collections.abc import Callable, Iterable
from contextlib import suppress
from itertools import chain

from betty.asyncio import ResolvableAwaitable, resolve_await
from betty.definition import (
    Definition,
    HasDefinition,
    ResolvableDefinition,
)
from betty.inspect import is_runtime_checkable_sequence
from betty.requirement import UnmetRequirement
from betty.service import ServiceLevel
from betty.types import RuntimeCheckableSequence

type Discovery[DefinitionT: Definition = Definition] = (
    ResolvableDefinition[DefinitionT]
    | RuntimeCheckableSequence[Discovery[DefinitionT]]
    | Callable[[ServiceLevel], ResolvableAwaitable[Iterable[Discovery[DefinitionT]]]]
)


async def discover[DefinitionT: Definition](
    services: ServiceLevel, /, *discoveries: Discovery[DefinitionT]
) -> Iterable[DefinitionT]:
    """
    Discover definitions.
    """
    return chain(
        *await gather(*[_discover(discovery, services) for discovery in discoveries])
    )


async def _discover[DefinitionT: Definition](
    discovery: Discovery[DefinitionT], services: ServiceLevel, /
) -> Iterable[DefinitionT]:
    if isinstance(discovery, Definition):
        return (discovery,)  # ty: ignore[invalid-explicit-return]
    if isinstance(discovery, type) and issubclass(discovery, HasDefinition):
        return (discovery.definition,)
    if is_runtime_checkable_sequence(discovery):
        return await discover(services, *discovery)
    with suppress(UnmetRequirement):
        return await discover(services, *await resolve_await(discovery(services)))
    return ()
