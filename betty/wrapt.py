"""
Decorators.
"""

from __future__ import annotations

from abc import ABCMeta, abstractmethod
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from inspect import signature
from typing import TYPE_CHECKING, Any, Concatenate, final, overload, override

from wrapt import with_signature

if TYPE_CHECKING:
    from collections.abc import Mapping
    from inspect import Signature

    from betty.functools import Arg0Callable
    from betty.pipeline import Pipe


# @todo Do we even need subclasses? Because we can just do Vent(pipe) for things like require_dev().
# @todo Ah, yes, our future Arg1Inserter/Arg1Inlet. So, we'll need:
# @todo - Arg0Pipeline (base class)
# @todo - Arg0Pipe (for anything that does not change the signature)
# @todo - Arg1Inlet (for those that add an argument at position 1)
# @todo - Arg0Vent (for require_dev(). We need to wrap Vent() internally, so that the pipe can still be called directly if no decoration is used
@dataclass(frozen=True, slots=True)
class _Arg0Pipeline[WrappedArg0T, PipedArg0T, WrappedT, WrapperT](metaclass=ABCMeta):
    pipe: Pipe[WrappedArg0T, PipedArg0T]
    arg_type: type[WrappedArg0T]

    @overload
    async def __call__(self, arg: WrappedArg0T, /) -> PipedArg0T:
        pass

    @overload
    def __call__[**P, ReturnT](self, wrapped: WrappedT, /) -> WrapperT:
        pass

    @final
    def __call__(self, arg_or_wrapped, /):
        if isinstance(arg_or_wrapped, self.arg_type):
            return self.pipe(arg_or_wrapped)
        return self._decorate(arg_or_wrapped)

    @abstractmethod
    def _decorate(self, wrapped: WrappedT, /) -> WrapperT:
        pass


def _arg0_pipe_signature[ReturnT](
    wrapped: Arg0Callable[Any, Any, ReturnT], /
) -> Signature:
    # @todo
    return signature(wrapped)


class Arg0Pipe[WrappedArg0T, PipedArg0T, **P, ReturnT](
    _Arg0Pipeline[
        WrappedArg0T,
        PipedArg0T,
        Callable[Concatenate[WrappedArg0T, P], ReturnT],
        Callable[Concatenate[PipedArg0T, P], ReturnT],
    ]
):
    """
    A decorator that pipes (transforms) the first positional argument.
    """

    @final
    @override
    @with_signature(factory=_arg0_pipe_signature)
    def _decorate(
        self,
        wrapped: Callable[Concatenate[WrappedArg0T, P], ReturnT],
        _instance: Any,
        args: Sequence[Any],
        kwargs: Mapping[str, Any],
        /,
    ) -> ReturnT:
        return wrapped(self.pipe(args[0]), *args[1:], **kwargs)
