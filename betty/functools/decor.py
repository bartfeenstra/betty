"""
The function decoration API.
"""

from __future__ import annotations

__lazy_modules__ = {"collections.abc", "functools"}

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from typing import (
    Any,
    Concatenate,
    Protocol,
    Self,
    TypeIs,
    final,
    overload,
    runtime_checkable,
)

type WrapperType[
    **WrapperP,
    WrapperReturnT,
    **WrappedP,
    WrappedReturnT,
] = Callable[[Callable[WrappedP, WrappedReturnT]], Callable[WrapperP, WrapperReturnT]]

type WrappedType[**P, ReturnT] = (
    _WrappedDescriptorType[P, ReturnT] | Callable[P, ReturnT]
)


@runtime_checkable
class _WrappedDescriptorType[**P, ReturnT](Protocol):
    def __get__[T](
        self, instance: T | None, owner: type[T] | None = None, /
    ) -> Callable[P, ReturnT]:
        pass  # pragma: nocover


@final
class Wrapped[**P, ReturnT]:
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
        self._wrapped = wrapper(
            wrapped,  # ty: ignore[invalid-argument-type]
        )
        self._wrapper = wrapper

    def __get__[T](
        self, instance: T | None, owner: type[T] | None = None
    ) -> Callable[P, ReturnT]:
        if isinstance(self.__wrapped__, _WrappedDescriptorType):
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
class Arg0Transformer[ArgOutT, ArgInT]:
    """
    A wrapper that transforms the first positional argument.
    """

    __slots__ = ("_is_arg", "_transform", "_wrapper")

    def __init__(
        self,
        transform: Callable[[ArgInT], ArgOutT],
        is_arg: Callable[[Any], TypeIs[ArgInT]] = _is_any,
        /,
    ):
        self._is_arg = is_arg
        self._transform = transform
        self._wrapper = partial(_Arg0Transformer, transform)

    @overload
    async def __call__(self, arg: ArgInT, /) -> ArgOutT:
        pass

    @overload
    def __call__(self) -> Self:
        pass

    @overload
    def __call__[**P, ReturnT](
        self, wrapped: WrappedType[Concatenate[ArgOutT, P], ReturnT], /
    ) -> Wrapped[Concatenate[ArgInT, P], ReturnT]:
        pass

    @final
    def __call__(self, arg_or_wrapped=None, *args, **kwargs):
        """
        Transform the argument.
        """
        if arg_or_wrapped is None:
            return self
        if self._is_arg(arg_or_wrapped):
            return self._transform(arg_or_wrapped)
        return Wrapped(self._wrapper, arg_or_wrapped)


@final
@dataclass(frozen=True, slots=True)
class _Arg0Transformer[ArgOutT, ArgInT, **P, ReturnT]:
    transform: Callable[[ArgInT], ArgOutT]
    wrapped: Callable[Concatenate[ArgOutT, P], ReturnT]

    def __call__(self, arg: ArgInT, /, *args: P.args, **kwargs: P.kwargs) -> ReturnT:
        return self.wrapped(self.transform(arg), *args, **kwargs)
