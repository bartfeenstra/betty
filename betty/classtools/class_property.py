"""
Class properties.
"""

from collections.abc import Callable
from typing import final


@final
class ClassProperty[OwnerT, ValueT]:
    """
    A class property.
    """

    __slots__ = ("_getter",)

    def __init__(self, getter: Callable[[type[OwnerT]], ValueT], /):
        self._getter = getter

    def __get__(self, instance: None, owner: type[OwnerT]) -> ValueT:
        return self._getter(owner)
