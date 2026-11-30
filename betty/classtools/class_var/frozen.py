"""
Frozen class variables.
"""

from collections.abc import Callable
from typing import final


@final
class FrozenClassVar[OwnerT, ValueT]:
    """
    A frozen class variable.
    """

    __slots__ = ("_getter", "_value")

    def __init__(self, getter: Callable[[type[OwnerT]], ValueT], /):
        self._getter = getter

    def __set_name__(self, owner: type[OwnerT], name: str):
        self._value = self._getter(owner)
        del self._getter

    def __get__(self, instance: None, owner: type[OwnerT]) -> ValueT:
        return self._value
