"""
The mixin API.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.classtools", "betty.fqn", "types"}

from functools import singledispatch
from types import FunctionType
from typing import TYPE_CHECKING, Any, Final, final

from betty.classtools import update_method_cell_class
from betty.fqn import fqn

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from ty_extensions import Intersection

# @todo
type _Mixer[MemberT] = Callable[[Any, type], Callable[[type], MemberT]]


_builtin_members = (
    "__dict__",
    "__firstlineno__",
    "__module__",
    "__static_attributes__",
    "__weakref__",
)
"""
Members that are built-in and set automatically by Python for each class.
"""


@final
class Mixin[MixinT, *BaseTs]:
    """
    A mixin.
    """

    __slots__ = ("_bases", "_mixers", "mixin")

    def __init__(self, mixin: type[Intersection[MixinT, *BaseTs]], *bases: *BaseTs):
        for base in bases:
            # @todo Raise a helpful error
            assert isinstance(base, type)
            assert issubclass(mixin, base)
        # @todo Why is this public?
        self.mixin: Final[type[MixinT]] = mixin
        self._bases = bases
        self._mixers: Final[Mapping[str, _Mixer]] = {
            name: mix(value, name, mixin)
            for name, value in mixin.__dict__.items()
            if name not in _builtin_members
            for base in mixin.__bases__
            if name not in base.__dict__
        }

    @staticmethod
    def based[NewMixinT, *NewBaseTs](
        *bases: *NewBaseTs,
    ) -> Callable[[type[NewMixinT]], Mixin[NewMixinT, *NewBaseTs]]:
        """
        Create a new mixin decorator for the given base classes.
        """
        return lambda mixin: Mixin(mixin, *bases)

    def __call__[MixT](
        self, mix_cls: type[Intersection[MixT, *BaseTs]], /
    ) -> type[MixT]:
        """
        Apply the mixin to the given class.
        """
        for base in self._bases:
            # @todo Raise a helpful error
            assert isinstance(base, type)
            assert issubclass(mix_cls, base)
        for member, mixer in self._mixers.items():
            setattr(mix, member, mixer(member, mix_cls))
        return mix_cls


@singledispatch
def mix[MemberT](
    member_value: Any, member_name: str, mixin_cls: type, /
) -> _Mixer[MemberT]:
    """
    Create a mixer for a member.
    """
    raise TypeError(
        f"Cannot mix in member {fqn(mixin_cls)}.{member_name} of type {fqn(type(member_value))}. Mixable member types are {', '.join(sorted(map(fqn, mix.registry.keys())))}"
    )


@mix.register
def _mix_method(
    member_value: FunctionType, member_name: str, mixin_cls: type, /
) -> FunctionType:
    def __mix_method(mixed_cls: type, /) -> FunctionType:
        mixed = FunctionType(
            member_value.__code__,
            member_value.__globals__,
            member_name,
            member_value.__defaults__,
            member_value.__closure__,
            member_value.__kwdefaults__,
        )
        update_method_cell_class(member_value, mixed_cls, mixin_cls)
        return mixed

    return __mix_method
