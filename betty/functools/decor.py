"""
The function decoration API.
"""

from __future__ import annotations

__lazy_modules__ = {"collections.abc", "functools"}

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from typing import Any, Concatenate, Self, TypeIs, final, overload

from betty.types import DunderGet

type WrapperType[
    **WrapperP,
    WrapperReturnT,
    **WrappedP,
    WrappedReturnT,
] = Callable[
    [WrappedType[WrappedP, WrappedReturnT]], Callable[WrapperP, WrapperReturnT]
]

# @todo What if we cannot determine the signature until call-time, and we need to put a type hint on the owner for self/cls?
type WrappedType[**P, ReturnT] = (
    DunderGet[Any, Callable[P, ReturnT]] | Callable[P, ReturnT]
)


# @todo Replace this with wrapt?
@final
class Wrap[**P, ReturnT]:
    """
    Apply a wrapper to a callable.
    """

    __slots__ = "__wrapped__", "_wrapped", "_wrapper"

    def __init__[**WrappedP, WrappedReturnT](
        self,
        wrapper: WrapperType[P, ReturnT, WrappedP, WrappedReturnT],
        wrapped: WrappedType[WrappedP, WrappedReturnT],
        /,
    ):
        self.__wrapped__ = wrapped
        self._wrapped = wrapper(wrapped)
        self._wrapper = wrapper

    def __get__[T](
        self, instance: T | None, owner: type[T] | None = None
    ) -> Callable[P, ReturnT]:
        if isinstance(self.__wrapped__, DunderGet):
            return self._wrapper(self.__wrapped__.__get__(instance, owner))
        return self

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> ReturnT:
        """
        Call the wrapped function.
        """
        return self._wrapped(*args, **kwargs)


def _is_any(_arg: Any, /) -> TypeIs[Any]:
    return True


@final
class Arg0Transformer[WrappedArg0T, TransformedArg0T]:
    """
    A wrapper that transforms the first positional argument.
    """

    __slots__ = ("_is_arg", "_transform", "_wrapper")

    def __init__(
        self,
        transform: Callable[[WrappedArg0T], TransformedArg0T],
        is_arg: Callable[[Any], TypeIs[WrappedArg0T]] = _is_any,
        /,
    ):
        self._wrapper = partial(_Arg0Transformer, transform)
        self._is_arg = is_arg
        self._transform = transform

    @overload
    async def __call__(self, arg: WrappedArg0T, /) -> TransformedArg0T:
        pass

    @overload
    def __call__(self) -> Self:
        pass

    @overload
    def __call__[**P, ReturnT](
        self, wrapped: WrappedType[Concatenate[TransformedArg0T, P], ReturnT], /
    ) -> Wrap[Concatenate[WrappedArg0T, P], ReturnT]:
        pass

    @final
    def __call__(self, arg_or_wrapped=None, *args, **kwargs):
        """
        Wrap a callable, or just return the transformed argument.
        """
        if arg_or_wrapped is None:
            return self
        if self._is_arg(arg_or_wrapped):
            return self._transform(arg_or_wrapped)
        return Wrap(self._wrapper, arg_or_wrapped)


@final
@dataclass(frozen=True, slots=True)
class _Arg0Transformer[WrappedArg0T, TransformedArg0T, **P, ReturnT]:
    transform: Callable[[WrappedArg0T], TransformedArg0T]
    wrapped: Callable[Concatenate[TransformedArg0T, P], ReturnT]

    def __call__(
        self, arg: WrappedArg0T, /, *args: P.args, **kwargs: P.kwargs
    ) -> ReturnT:
        return self.wrapped(self.transform(arg), *args, **kwargs)
