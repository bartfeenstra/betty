"""
Base class tools.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.fqn"}

from typing import final

from betty.fqn import fqn


@final
class InvalidMeta(TypeError):
    """
    Raised when a class has the wrong metaclass.
    """

    def __init__(self, cls: type, meta: type[type], /):
        super().__init__(
            f"{fqn(cls)} must use {fqn(meta)} as its metaclass, but instead uses {fqn(type(cls))}"
        )


@final
class MissingBase(TypeError):
    """
    Raised when a class does not subclass a required base class.
    """

    def __init__(self, cls: type, base: type, /):
        super().__init__(f"{fqn(cls)} must subclass {fqn(base)}")


@final
class ExtraBase(TypeError):
    """
    Raised when a class subclasses a disallowed base class.
    """

    def __init__(self, cls: type, base: type, /):
        super().__init__(f"{fqn(cls)} must not subclass {fqn(base)}")


def assert_base(
    cls: type, *bases: type, extra: bool = False, meta: type[type] | None = None
) -> None:
    """
    Assert that a class subclasses the given base classes.
    """
    if meta and not issubclass(type(cls), meta):
        raise InvalidMeta(cls, meta)
    mro = set(cls.__mro__)
    for base in bases:
        if base not in mro:
            raise MissingBase(cls, base)
    if not extra:
        for base in mro ^ {cls, object}:
            if base not in bases:
                raise ExtraBase(cls, base)
