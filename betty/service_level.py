"""
Service levels.
"""

from __future__ import annotations

from abc import ABCMeta, abstractmethod
from typing import TYPE_CHECKING, Any, Final, Self, final, override

from typing_extensions import disjoint_base

from betty.freezers.life_cycle import FrozenOnBootstrap
from betty.life_cycle.manage import ManagedLifeCycle
from betty.prop import HasProps

if TYPE_CHECKING:
    from collections.abc import Iterable


@disjoint_base
class ServiceContainer[ServiceLevelT: ServiceLevel](
    FrozenOnBootstrap, HasProps, ManagedLifeCycle, metaclass=ABCMeta
):
    """
    A service container.
    """

    @property
    @abstractmethod
    def level(self) -> ServiceLevelT:
        """
        The nearest available service level.
        """

    @property
    @abstractmethod
    def levels(self) -> Iterable[ServiceLevel]:
        """
        All available service levels, all the way upstream.
        """


@disjoint_base
class ServiceLevel(ServiceContainer):
    """
    A service level.
    """

    def __init__(self, *args: Any, upstream: ServiceLevel | None = None, **kwargs: Any):
        from betty.factory import Factory

        super().__init__(*args, **kwargs)
        self.__upstream = upstream
        self.factory: Final[Factory] = Factory(self)
        """
        The object factory.
        """

    @final
    @override
    @property
    def level(self) -> Self:
        return self

    @final
    @override
    @property
    def levels(self) -> Iterable[ServiceLevel]:
        yield self
        if self.__upstream:
            yield from self.__upstream.levels
