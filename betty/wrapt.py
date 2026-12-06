from __future__ import annotations

from typing import TYPE_CHECKING, Any, final, overload

from wrapt import with_signature

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from inspect import Signature

    from betty.functools import Arg0Callable
    from betty.pipeline import Pipe


# @todo
def _arg0_pipe_signature[ReturnT](
    wrapped: Arg0Callable[Any, Any, ReturnT], /
) -> Signature:
    raise NotImplementedError


# @todo - Add Arg0Inspector/Arg0Viewer/Arg0Observer for things like require_dev() (actually, can't we use @contextmanager to make it a decorator?)
# @todo - Add an Arg0*** base class for anything that acts on the first argument (and that one alone).
# @todo
# @todo Also, think pipeline terminology:
# @todo - "Arg0Vent" for inspector/viewer/observer
# @todo - "Arg0Pipe" for transformer
# @todo - "Arg1Inlet" for inserter?
# @todo
# @todo Should any of this move to the pipeline API?
# @todo It's as if arg0 is the pipeline and the other args and kwargs are just traveling with.
# @todo
# @todo
@final
class Arg0Pipe[WrappedArg0T, PipedArg0T]:
    """
    A decorator that pipes (transforms) the first positional argument.
    """

    __slots__ = ("_arg_type", "_pipe")

    def __init__(
        self,
        pipe: Pipe[WrappedArg0T, PipedArg0T],
        arg_type: type[WrappedArg0T] = object,
        /,
    ):
        self._arg_type = arg_type
        self._pipe = pipe

    @overload
    async def __call__(self, arg: WrappedArg0T, /) -> PipedArg0T:
        pass

    @overload
    def __call__[**P, ReturnT](
        self, wrapped: Arg0Callable[WrappedArg0T, P, ReturnT], /
    ) -> Arg0Callable[PipedArg0T, P, ReturnT]:
        pass

    def __call__(self, arg_or_wrapped, /):
        """
        Return the transformed argument when called with ``WrappedArg0T``, or decorate a callable when called with a callable.
        """
        if isinstance(arg_or_wrapped, self._arg_type):
            return self._pipe(arg_or_wrapped)
        return self._decorate(arg_or_wrapped)

    @with_signature(factory=_arg0_pipe_signature)
    def _decorate[**P, ReturnT](
        self,
        wrapped: Arg0Callable[WrappedArg0T, Any, ReturnT],
        _instance: Any,
        args: Sequence[Any],
        kwargs: Mapping[str, Any],
        /,
    ) -> Arg0Callable[PipedArg0T, P, ReturnT]:
        # @todo
        raise NotImplementedError
