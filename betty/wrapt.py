from __future__ import annotations

from typing import TYPE_CHECKING, Any, TypeIs, final, overload

from wrapt import with_signature

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from inspect import Signature

    from betty.functools import Arg0Callable


# @todo
def _arg0_transformer_signature[ReturnT](
    wrapped: Arg0Callable[Any, Any, ReturnT], /
) -> Signature:
    raise NotImplementedError


def _is_arg(_arg: Any, /) -> TypeIs[Any]:
    return True


# @todo - Add Arg0Inspector/Arg0Viewer/Arg0Observer for things like require_dev()
# @todo - Add an Arg0*** base class for anything that acts on the first argument (and that one alone).
# @todo
# @todo Also, think pipeline terminology:
# @todo - "vent" for inspector/viewer/observer
# @todo - "pipe" for transformer
# @todo - what for inserter?
# @todo
# @todo
@final
class Arg0Transformer[WrappedArg0T, TransformedArg0T]:
    """
    A decorator that transforms the first positional argument.
    """

    __slots__ = ("_is_arg", "_transform")

    def __init__(
        self,
        transform: Callable[[WrappedArg0T], TransformedArg0T],
        # @todo Can we reduce this to a type, and internally always use isinstance()?
        is_arg: Callable[[Any], TypeIs[WrappedArg0T]] = _is_arg,
        /,
    ):
        self._is_arg = is_arg
        self._transform = transform

    @overload
    async def __call__(self, arg: WrappedArg0T, /) -> TransformedArg0T:
        pass

    @overload
    def __call__[**P, ReturnT](
        self, wrapped: Arg0Callable[WrappedArg0T, P, ReturnT], /
    ) -> Arg0Callable[TransformedArg0T, P, ReturnT]:
        pass

    def __call__(self, arg_or_wrapped, /):
        """
        Return the transformed argument when called with ``WrappedArg0T``, or decorate a callable when called with a callable.
        """
        if self._is_arg(arg_or_wrapped):
            return self._transform(arg_or_wrapped)
        return self._decorate(arg_or_wrapped)

    @with_signature(factory=_arg0_transformer_signature)
    def _decorate[**P, ReturnT](
        self,
        wrapped: Arg0Callable[WrappedArg0T, Any, ReturnT],
        _instance: Any,
        args: Sequence[Any],
        kwargs: Mapping[str, Any],
        /,
    ) -> Arg0Callable[TransformedArg0T, P, ReturnT]:
        # @todo
        raise NotImplementedError
