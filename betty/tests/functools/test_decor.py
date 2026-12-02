from __future__ import annotations

__lazy_modules__ = {"betty.functools.decor", "betty.pipeline", "betty.typing", "pytest"}

from typing import TYPE_CHECKING, Any, TypeIs

import pytest

from betty.functools.decor import Arg0Transformer, Wrapped
from betty.pipeline import pipe
from betty.typing import Unreachable

if TYPE_CHECKING:
    from collections.abc import Callable


def _wrap(f: Callable[[int], int], /) -> Callable[[int], tuple[int, int]]:
    def _wrapped(value: int, /) -> tuple[int, int]:
        f_value = f(value)
        return f_value, f_value

    return _wrapped


class TestWrapped:
    def test___call____without_callable(self) -> None:
        class _Descriptor:
            def __get__[T](
                self, instance: T | None, owner: type[T] | None = None
            ) -> Callable[[int], int]:
                raise Unreachable

        class Cls:
            @classmethod
            def f(cls, value: int, /) -> int:
                raise Unreachable

        f = Wrapped(_wrap, _Descriptor())
        with pytest.raises(TypeError):
            f(3)

    def test___call____with_named_function(self) -> None:
        def _f(value: int, /) -> int:
            return value**2

        f = Wrapped(_wrap, _f)
        assert f(3) == (9, 9)

    def test___call____with_lambda(self) -> None:
        f = Wrapped(_wrap, lambda value: value**2)
        assert f(3) == (9, 9)

    def test___call____with_callable_instance(self) -> None:
        class F:
            def __call__(self, value: int, /) -> int:
                return value**2

        f = Wrapped(_wrap, F())
        assert f(3) == (9, 9)

    def test___get____with_lambda(self) -> None:
        class Cls:
            f = Wrapped(_wrap, lambda value: value**2)

        assert Cls.f(3) == (9, 9)

    def test___get____with_static_method(self) -> None:
        class Cls:
            @staticmethod
            def _f(value: int, /) -> int:
                return value**2

            f = Wrapped(_wrap, _f)

        assert Cls.f(3) == (9, 9)

    def test___get____with_class_method(self) -> None:
        class Cls:
            @classmethod
            def _f(cls, value: int, /) -> int:
                return value**2

            f = Wrapped(_wrap, _f)

        assert Cls.f(3) == (9, 9)

    def test___get____with_instance_method(self) -> None:
        class Cls:
            def _f(self, value: int, /) -> int:
                return value**2

            f = Wrapped(_wrap, _f)

        assert Cls().f(3) == (9, 9)

    def test___get____with_callable_instance(self) -> None:
        class F:
            def __call__(self, value: int, /) -> int:
                return value**2

        class Cls:
            f = Wrapped(_wrap, F())

        assert Cls.f(3) == (9, 9)


class TestArg0Transformer:
    @staticmethod
    def _is_arg(arg: Any, /) -> TypeIs[bool]:
        return isinstance(arg, bool)

    @staticmethod
    def _transform(arg: bool) -> str:
        return str(arg).upper()

    def test___call____without_arguments(self) -> None:
        sut = Arg0Transformer(pipe)
        assert sut() is sut

    def test___call____with_arg(self) -> None:
        sut = Arg0Transformer(self._transform, self._is_arg)
        assert sut(True) == "TRUE"

    def test___call____with_wrapped(self) -> None:
        def _wrapped[T](arg: T, /) -> tuple[T, T]:
            return arg, arg

        sut = Arg0Transformer(self._transform, self._is_arg)
        assert sut(_wrapped)(True) == ("TRUE", "TRUE")
