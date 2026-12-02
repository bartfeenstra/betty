"""
Requirements checking.
"""

from __future__ import annotations

__lazy_modules__ = {"asyncio", "betty.asyncio"}

from asyncio import gather
from typing import TYPE_CHECKING

from betty.asyncio import resolve_await
from betty.exception import HumanFacingException

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Iterable

    from betty.service import ServiceLevel

type Requirement[CheckT] = Callable[[ServiceLevel], Awaitable[CheckT] | CheckT]


class UnmetRequirement(HumanFacingException):
    """
    Raised when a requirement is not met.
    """


type Requires[CheckT] = Iterable[Requirement[CheckT]]


async def check(services: ServiceLevel, /, *requirements: Requirement) -> bool:
    """
    Check if one or more requirements are met.
    """
    try:
        await gather(*[
            resolve_await(requirement(services)) for requirement in requirements
        ])
    except UnmetRequirement:
        return False
    return True
