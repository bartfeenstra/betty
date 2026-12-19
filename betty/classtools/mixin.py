"""
The mixin API.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.fqn", "inspect"}


from abc import update_abstractmethods
from inspect import getmembers, isfunction
from typing import TYPE_CHECKING, Final, final

from betty.fqn import fqn, relative_to

if TYPE_CHECKING:
    from ty_extensions import Intersection


# @todo What if we do @mixin(
# @todo
# @todo
@final
class Mixin[MixinT, MixedT]:
    """
    A mixin.
    """

    __slots__ = ("_methods", "mixin")

    def __init__(self, mixin: type[MixinT], /):
        self.mixin: Final[type[MixinT]] = mixin
        mixin_fqn = fqn(mixin)
        self._methods = tuple(
            getmembers(
                mixin,
                lambda member: (
                    isfunction(member) and relative_to(mixin_fqn, fqn(member))
                ),
            )
        )

    def __call__[MixT](
        self, mix: type[Intersection[MixT, MixedT]], /
    ) -> type[Intersection[MixT, MixedT]]:
        """
        Apply the mixin to the given class.
        """
        for name, method in self._methods:
            setattr(mix, name, method)
        update_abstractmethods(mix)
        return mix
