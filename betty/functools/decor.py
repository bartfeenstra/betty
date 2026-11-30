"""
The function decoration API.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol, Self, final, overload, runtime_checkable

type DecoratorCallableType[
    **DecoratorP,
    DecoratorReturnT,
    **DecoratedP,
    DecoratedReturnT,
] = Callable[
    [Callable[DecoratedP, DecoratedReturnT]], Callable[DecoratorP, DecoratorReturnT]
]

type DecoratedCallableType[**P, ReturnT] = (
    _DecoratedDescriptorCallableType[P, ReturnT] | Callable[P, ReturnT]
)


@runtime_checkable
class _DecoratedDescriptorCallableType[**P, ReturnT](Protocol):
    def __get__[T](
        self, instance: T | None, owner: type[T] | None = None, /
    ) -> Callable[P, ReturnT]:
        pass  # pragma: nocover


@final
class DecoratedCallable[**P, ReturnT]:
    """
    Apply a decorator to a callable.
    """

    __slots__ = "_decorated", "_decorator"

    def __init__[**DecoratedP, DecoratedReturnT](
        self,
        decorator: DecoratorCallableType[P, ReturnT, DecoratedP, DecoratedReturnT],
        decorated: DecoratedCallableType[DecoratedP, DecoratedReturnT],
        /,
    ):
        self._decorator = decorator
        self._decorated = decorated

    def __get__[T](
        self, instance: T | None, owner: type[T] | None = None
    ) -> Callable[P, ReturnT]:
        if isinstance(self._decorated, _DecoratedDescriptorCallableType):
            decorated = self._decorated.__get__(instance, owner)
        else:
            decorated = self._decorated
        return self._decorator(decorated)

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> ReturnT:
        """
        Call the decorated function.
        """
        if not callable(self._decorated):
            raise TypeError(f"{self._decorated} is not supported")
        return self._decorator(
            self._decorated,  # ty:ignore[invalid-argument-type]
        )(*args, **kwargs)


class CallableDecorator[**P, ReturnT, **DecoratedP, DecoratedReturnT]:
    """
    An object capable of decorating a callable.
    """

    def __init__(
        self,
        *,
        callable_decorator: DecoratorCallableType[
            P, ReturnT, DecoratedP, DecoratedReturnT
        ],
    ):
        self.__callable_decorator = callable_decorator

    @overload
    def __call__(self) -> Self:
        pass

    @overload
    def __call__(
        self, decorated: DecoratedCallableType[DecoratedP, DecoratedReturnT], /
    ) -> DecoratedCallable[P, ReturnT]:
        pass

    def __call__(self, decorated=None):
        """
        Decorate a callable.
        """
        if decorated is None:
            return self
        return DecoratedCallable(self.__callable_decorator, decorated)
