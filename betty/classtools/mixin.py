"""
The mixin API.

Mixins allow code sharing between classes, without subclassing.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.classtools.base",
    "betty.fqn",
    "betty.functools.closure",
    "contextlib",
    "types",
}

from abc import update_abstractmethods
from contextlib import AbstractContextManager, ExitStack, contextmanager
from functools import singledispatch
from types import FunctionType
from typing import TYPE_CHECKING, Any, Final, final

from betty.classtools.base import assert_base
from betty.fqn import fqn
from betty.frozen import default_frozen_types
from betty.functools.closure import replace

if TYPE_CHECKING:
    from collections.abc import Callable, Generator, Iterable, Set

    from ty_extensions import Intersection

type MemberMixer = Callable[[type], AbstractContextManager[Any]]


__ignore_members_abc = {
    "__abstractmethods__",
    "_abc_impl",
}

__ignore_members_builtin = {
    "__annotations__",
    "__dict__",
    "__doc__",
    "__firstlineno__",
    "__module__",
    "__static_attributes__",
    "__weakref__",
}

_ignore_members: Final[Set[str]] = __ignore_members_abc | __ignore_members_builtin
"""
Members that are to be ignored and never to be mixed in.
"""


@final
class _Mixer[T]:
    __slots__ = ("_bases", "_meta", "_mixers")

    def __init__(self, mixin_: type[Intersection[T, Any]], bases: tuple[type, ...], /):
        assert_base(mixin_, *bases)
        self._meta = type(mixin_)
        self._bases = bases
        self._mixers = {
            name: mix(value, mixin_)
            for name, value in mixin_.__dict__.items()
            if name not in _ignore_members
            for base in mixin_.__bases__
            if name not in base.__dict__ or base.__dict__[name] != value
        }

    def __call__[TargetT: type](
        self, target: Intersection[type[T], TargetT], /
    ) -> TargetT:
        """
        Apply the mixin to the given class.
        """
        assert_base(target, *self._bases, extra=True, meta=self._meta)
        for member, mixer in self._mixers.items():
            if member in target.__dict__:
                continue
            with mixer(target) as target_member:
                setattr(target, member, target_member)
        return target


@final
class _MixerBuilder[T]:
    __slots__ = ("_bases",)

    def __init__(self, bases: tuple[type, ...] = (), /):
        self._bases = bases

    def __call__(self, target: type[T], /) -> _Mixer[T]:
        return _Mixer(target, self._bases)

    def base[BaseT](
        self, base: type[BaseT], /
    ) -> _MixerBuilder[Intersection[T, BaseT]]:
        return _MixerBuilder((*self._bases, base))


mixin: Final[_MixerBuilder[object]] = _MixerBuilder()
"""
Decorate a class to be a mixin.
"""


@singledispatch
def mix(member_value: Any, mixin_: type, /) -> MemberMixer:
    """
    Create a mixer for a member.
    """
    raise TypeError(
        f"Cannot mix {fqn(type(member_value))} from {fqn(mixin_)}. Mixable member types are {', '.join(sorted(map(fqn, mix.registry.keys())))}"
    )


def mixed_pipe[T](type_: type[T], /) -> None:
    """
    Pipe members of the given type(s) verbatim when mixing.
    """

    @mix.register(type_)
    def _mix(
        member,  # noqa: ANN001
        _mixin: type,
        /,
    ) -> MemberMixer:
        @contextmanager
        def __mix(_target: type, /) -> Generator[T]:
            yield member

        return __mix


for _default_frozen_type in default_frozen_types:
    mixed_pipe(_default_frozen_type)


def mixed_iterable[T](type_: Intersection[type[T], Callable[[Iterable], T]], /) -> None:
    """
    Mix the given type as an iterable, and mix its values too.
    """

    @mix.register(type_)
    def _mix(
        member,  # noqa: ANN001
        mixin_: type,
        /,
    ) -> MemberMixer:
        mixers = [mix(item, mixin_) for item in member]

        @contextmanager
        def __mix(target: type, /) -> Generator[T]:
            with ExitStack() as stack:
                yield type_(stack.enter_context(mixer(target)) for mixer in mixers)

        return __mix


mixed_iterable(list)
mixed_iterable(set)
mixed_iterable(tuple)


@mix.register
def mix_function(member: FunctionType, mixin_: type, /) -> MemberMixer:
    """
    Create a mixer for a function.
    """

    @contextmanager
    def _mix(target: type, /) -> Generator[FunctionType]:
        target_function = FunctionType(
            member.__code__,
            member.__globals__,
            member.__name__,
            member.__defaults__,
            replace(member, "__class__", target, mixin_),
            member.__kwdefaults__,
        )
        for function_member_name, function_member_value in member.__dict__.items():
            with mix(function_member_value, mixin_)(
                target
            ) as target_function_member_value:
                setattr(
                    target_function, function_member_name, target_function_member_value
                )
        yield target_function
        update_abstractmethods(target)

    return _mix


@mix.register
def mix_method(member: classmethod | staticmethod, mixin_: type, /) -> MemberMixer:
    """
    Create a mixer for a :py:class:`classmethod` or :py:class:`staticmethod`.
    """

    @contextmanager
    def _mix(target: type, /) -> Generator[classmethod | staticmethod]:
        with mix(member.__wrapped__, mixin_)(target) as target_wrapped:
            yield type(member)(target_wrapped)

    return _mix


@mix.register
def mix_property(member: property, mixin_: type, /) -> MemberMixer:
    """
    Create a mixer for a :py:class:`property`.
    """

    @contextmanager
    def _mix(target: type, /) -> Generator[property]:
        with (
            mix(member.fget, mixin_)(target) as target_fget,
            mix(member.fset, mixin_)(target) as target_fset,
            mix(member.fdel, mixin_)(target) as target_fdel,
        ):
            yield property(target_fget, target_fset, target_fdel)

    return _mix
