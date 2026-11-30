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


# @todo Is there something in the stdlib or typeshed for this?
# @todo If not, add our own?
# @todo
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
    ) -> Wrapped[Concatenate[WrappedArg0T, P], ReturnT]:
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
class _Arg0Transformer[WrappedArg0T, TransformedArg0T, **P, ReturnT]:
    transform: Callable[[WrappedArg0T], TransformedArg0T]
    wrapped: Callable[Concatenate[TransformedArg0T, P], ReturnT]

    def __call__(
        self, arg: WrappedArg0T, /, *args: P.args, **kwargs: P.kwargs
    ) -> ReturnT:
        return self.wrapped(self.transform(arg), *args, **kwargs)


@final
class Arg1Inserter[Arg0T, Arg1T]:
    """
    A wrapper that inserts a positional argument at position 1.
    """

    __slots__ = ("_insert", "_is_arg", "_wrapper")

    def __init__(
        self,
        insert: Callable[[Arg0T], Arg1T],
        is_arg: Callable[[Any], TypeIs[Arg0T]] = _is_any,
        /,
    ):
        self._wrapper = partial(_Arg1Inserter, insert)
        self._is_arg = is_arg
        self._insert = insert

    @overload
    def __call__(self) -> Self:
        pass

    @overload
    async def __call__(self, arg: Arg0T, /) -> Arg1T:
        pass

    @overload
    def __call__[**P, ReturnT](
        self, wrapped: WrappedType[Concatenate[Arg0T, P], ReturnT], /
    ) -> Wrapped[Concatenate[Arg0T, Arg1T, P], ReturnT]:
        pass

    @final
    def __call__(self, arg_or_wrapped=None, *args, **kwargs):
        """
        Wrap a callable, or chec.
        """
        if arg_or_wrapped is None:
            return self
        if self._is_arg(arg_or_wrapped):
            return self._insert(arg_or_wrapped)
        return Wrapped(self._wrapper, arg_or_wrapped)


@final
@dataclass(frozen=True, slots=True)
class _Arg1Inserter[Arg0T, Arg1T, **P, ReturnT]:
    insert: Callable[[Arg0T], Arg1T]
    wrapped: Callable[Concatenate[Arg0T, Arg1T, P], ReturnT]

    def __call__(self, arg0: Arg0T, /, *args: P.args, **kwargs: P.kwargs) -> ReturnT:
        return self.wrapped(arg0, self.insert(arg0), *args, **kwargs)
