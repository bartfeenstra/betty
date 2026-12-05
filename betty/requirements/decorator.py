"""
Use requirements as decorators.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Concatenate, final, overload

from wrapt import with_signature

from betty.service import ServiceLevel, ServiceLevelCallable

if TYPE_CHECKING:
    from collections.abc import Awaitable, Mapping, Sequence

    from betty.requirement import Requirement


def _wrapped_signature[ReturnT](wrapped: ServiceLevelCallable[Any, Any, ReturnT], /):
    raise NotImplementedError


@final
class RequirableDecorator[CheckT]:
    """
    A decorator that checks a requirement first.
    """

    def __init__(self, requirement: Requirement[CheckT], /):
        self._requirement = requirement

    @overload
    async def __call__(self, services: ServiceLevel, /) -> CheckT:
        pass

    @overload
    def __call__[**P, ReturnT](
        self,
        wrapped: DecoratedCallableType[
            Concatenate[CheckT, P], ResolvableAwaitable[ReturnT]
        ],
        /,
    ) -> DecoratedCallable[Concatenate[ServiceLevel, P], Awaitable[ReturnT]]:
        pass

    def __call__(self, arg, /):
        if isinstance(arg, ServiceLevel):
            return self._requirement(arg)
        return self._decorate(arg)

    @with_signature(factory=_wrapped_signature)
    def _decorate[ReturnT](
        self,
        wrapped: ServiceLevelCallable[Any, Any, ReturnT],
        _instance: Any,
        args: Sequence[Any],
        kwargs: Mapping[str, Any],
        /,
    ):
        # @todo
        raise NotImplementedError
