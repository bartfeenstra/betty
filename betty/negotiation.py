"""
The negotiation API.
"""

from __future__ import annotations

from abc import ABCMeta, abstractmethod
from typing import TYPE_CHECKING, Final, final, override

from typing_extensions import sentinel

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Mapping

NoKey = sentinel("NoKey")
_NoMatch = sentinel("_NoMatch")


class Negotiator[KeyT, ResolvableKeyT, MatchT, UnsupportedT: Exception](
    metaclass=ABCMeta
):
    """
    Negotiate the best match against available targets.
    """

    __slots__ = ()

    @abstractmethod
    def _new_unsupported(self, key: ResolvableKeyT | KeyT, /) -> UnsupportedT:
        """
        Create a new error for an unsupported key.
        """

    @abstractmethod
    def request(self, key: ResolvableKeyT | KeyT, /) -> MatchT | None:
        """
        Request a match by a key.
        """

    @final
    def require(self, key: ResolvableKeyT | KeyT, /) -> MatchT:
        """
        Require a match by a key.
        """
        if match := self.request(key):
            return match
        raise self._new_unsupported(key)


# @todo Consider refactoring this onto Catalog, so its more consistent and we can easily use it
# @todo to override plugin services.
# @todo
# @todo
class MappingNegotiator[KeyT, ResolvableKeyT, MatchT, UnsupportedT: Exception, ValueT](
    Negotiator[KeyT, ResolvableKeyT, MatchT, UnsupportedT]
):
    """
    A negotiator backed by a mapping.
    """

    __slots__ = ("__match", "_resolve", "_values")

    def __init__(
        self,
        keyer: Callable[[ValueT], Iterable[KeyT]],
        matcher: Callable[[KeyT, ValueT], MatchT],
        resolver: Callable[[ResolvableKeyT | KeyT], KeyT | NoKey],
        /,
        *values: ValueT,
    ):
        self.__match = matcher
        self._resolve: Final[Callable[[ResolvableKeyT | KeyT], KeyT | NoKey]] = resolver
        self._values: Final[Mapping[KeyT, ValueT]] = {
            key: target for target in reversed(values) for key in keyer(target)
        }

    @final
    @override
    def request(self, key: ResolvableKeyT | KeyT, /) -> MatchT | None:
        resolved_key = self._resolve(key)
        if resolved_key is NoKey:
            return None
        value = self._values.get(resolved_key, _NoMatch)
        if value is _NoMatch:
            return None
        return self.__match(resolved_key, value)
