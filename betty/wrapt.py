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


# @todo Should this be a Pipeline?
# @todo Should we merge all of this into the pipeline API?
# @todo
# @todo We want to keep this as separate classes, though, because of the input type discriminator/isinstance() check.
# @todo Regular pipelines never need anything like that and because it is only 99.9999999% safe, let's not require it
# @todo in the base API.
@dataclass(frozen=True, slots=True)
class _PipelineWrap[InputT, OutputT, WrappedT, WrapperT](metaclass=ABCMeta):
    pipe: Pipe[InputT, OutputT]
    input_type: type[InputT]

    @overload
    async def __call__(self, input_: InputT, /) -> OutputT:
        pass

    @overload
    def __call__[**P, ReturnT](self, wrapped: WrappedT, /) -> WrapperT:
        pass

    @final
    def __call__(self, input_or_wrapped, /):
        if isinstance(input_or_wrapped, self.input_type):
            return self.pipe(input_or_wrapped)
        return self._decorate(input_or_wrapped)

    @abstractmethod
    def _decorate(self, wrapped: WrappedT, /) -> WrapperT:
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
        Arg0Callable[InputT, P, ReturnT],
        Arg0Callable[OutputT, P, ReturnT],
    ]
):
    """
    A decorator that calls the wrapped callable with the first positional argument replaced by the pipe output.
    """

    @final
    @override
    @with_signature(factory=_pipe_wrap_signature)
    def _decorate(
        self,
        wrapped: Arg0Callable[InputT, P, ReturnT],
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
        ValueT,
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
    def _decorate(
        self,
        wrapped: Arg0Callable[ValueT, P, ReturnT],
        _instance: Any,
        args: Sequence[Any],
        kwargs: Mapping[str, Any],
        /,
    ) -> ReturnT:
        self.pipe(args[0])
        return wrapped(*args, **kwargs)
