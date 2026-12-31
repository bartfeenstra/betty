"""
Fully-qualified name handling.
"""

from __future__ import annotations

import re
from typing import Any, Final, Self, final


@final
class InvalidFqn(ValueError):
    """
    Raised when something is not a valid fully-qualified name.
    """

    def __init__(self, value: str, /):
        super().__init__(f'"{value}" is not a valid fully-qualified-name.')


class _ParsedFqn(str):
    __slots__ = ()


@final
class Fqn(str):
    """
    A fully qualified name.
    """

    __slots__ = ()
    _operator: Final[str] = "."
    _module_operator: Final[str] = ":"
    _pattern_name = r"[a-zA-Z0-9_]+"
    _pattern_module = f"{_pattern_name}(\\.{_pattern_name})*"
    _pattern_local = f".<locals>.{_pattern_name}"
    _pattern_qualname = f"{_pattern_name}(\\.({_pattern_name})|({_pattern_local}))"
    _pattern = re.compile(f"^{_pattern_module}(:{_pattern_qualname}*){{0,1}}$")

    def __new__(  # noqa: D102
        cls, value: Any, /
    ):
        if isinstance(value, _ParsedFqn):
            return super().__new__(cls, value)
        fqn = getattr(value, "__qualname__", "")
        if not fqn:
            fqn = getattr(value, "__name__", "")
        if fqn and (module := getattr(value, "__module__", None)):
            fqn = module + cls._module_operator + fqn
        if fqn:
            return super().__new__(cls, fqn)
        return cls(type(value))

    @classmethod
    def parse(cls, value: str, /) -> Self:
        """
        Parse a fully-qualified name string.
        """
        if cls._pattern.fullmatch(value) is None:
            raise InvalidFqn(value)
        return cls(_ParsedFqn(value))

    @property
    def parent(self) -> Fqn | None:
        """
        The target's parent, if any.
        """
        parent = self.replace(self._module_operator, self._operator).rsplit(
            self._operator, maxsplit=1
        )[0]
        if parent == self:
            return None
        return Fqn(_ParsedFqn(parent))

    @property
    def module(self) -> Fqn:
        """
        The target's module.
        """
        return Fqn(_ParsedFqn(self.split(self._module_operator)[0]))

    @property
    def name(self) -> str:
        """
        The target's own name.
        """
        return self.replace(self._module_operator, self._operator).split(
            self._operator
        )[-1]

    def relative_to(self, other: Any, /) -> bool:
        """
        Test if this fully qualified name is contained within another one.
        """
        other = Fqn(other)
        if other == self:
            return True
        if self.startswith(other + self._operator):
            return True
        return self.startswith(other + self._module_operator)

    def __truediv__(self, part: str, /) -> Fqn:
        return Fqn.parse(self + self._operator + part)
