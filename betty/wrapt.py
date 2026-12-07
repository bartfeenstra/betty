"""
Decorators.
"""

from __future__ import annotations

from abc import ABCMeta, abstractmethod
from dataclasses import dataclass
from inspect import signature
from typing import TYPE_CHECKING, Any, final, overload, override

from wrapt import decorator, with_signature

from betty.types import Arg0Callable

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from inspect import Signature

    from betty.pipeline import Pipe


# @todo Once this works, merge it into the pipeline API.
@dataclass(frozen=True, slots=True)
class _PipelineWrap[InputT, OutputT, WrappedT, WrapperT](metaclass=ABCMeta):
    pipe: Pipe[InputT, OutputT]
    input_type: type[InputT]

    @overload
    def __call__(self, input_: InputT, /) -> OutputT:
        pass

    @overload
    def __call__[**P, ReturnT](self, wrapped: WrappedT, /) -> WrapperT:
        pass

    @final
    def __call__(self, input_or_wrapped, /):
        if isinstance(input_or_wrapped, self.input_type):
            return self.pipe(input_or_wrapped)
        return self._wrap(input_or_wrapped)

    @abstractmethod
    def _wrap(self, wrapped: WrappedT, /) -> WrapperT:
        pass


def _pipe_wrap_signature[ReturnT](
    wrapped: Arg0Callable[Any, Any, ReturnT], /
) -> Signature:
    # @todo
    return signature(wrapped)


@final
class PipeWrap[InputT, OutputT, **P, ReturnT](
    _PipelineWrap[
        InputT,
        OutputT,
        Arg0Callable[OutputT, P, ReturnT],
        Arg0Callable[InputT, P, ReturnT],
    ]
):
    """
    A decorator that calls the wrapped callable with the first positional argument replaced by the pipe output.
    """

    @final
    @override
    @with_signature(factory=_pipe_wrap_signature)
    def _wrap(
        self,
        wrapped: Arg0Callable[OutputT, P, ReturnT],
        _instance: Any,
        args: Sequence[Any],
        kwargs: Mapping[str, Any],
        /,
    ) -> ReturnT:
        return wrapped(self.pipe(args[0]), *args[1:], **kwargs)


@final
class VentWrap[ValueT, **P, ReturnT](
    _PipelineWrap[
        ValueT,
        Any,
        Arg0Callable[ValueT, P, ReturnT],
        Arg0Callable[ValueT, P, ReturnT],
    ]
):
    """
    A decorator that passes the first positional argument to a pipe, and then calls the wrapped callable as normal.
    """

    @final
    @override
    @decorator
    def _wrap(
        self,
        wrapped: Arg0Callable[ValueT, P, ReturnT],
        _instance: Any,
        args: Sequence[Any],
        kwargs: Mapping[str, Any],
        /,
    ) -> ReturnT:
        self.pipe(args[0])
        return wrapped(*args, **kwargs)
