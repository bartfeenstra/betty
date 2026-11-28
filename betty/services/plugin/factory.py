"""
Plugin service factories.
"""

from __future__ import annotations

from abc import abstractmethod
from asyncio import gather
from collections.abc import Callable, MutableSequence
from functools import partial
from itertools import chain
from typing import TYPE_CHECKING, Any, Final, Protocol, Self, final, override

from betty.classtools.class_var import ClassVars
from betty.definition import ResolvableDefinition, resolve_definition
from betty.freezers.life_cycle import FrozenOnBootstrap
from betty.functools import LazyReCallable
from betty.life_cycle.manage import ManagedLifeCycle
from betty.plugin import PluginDefinition
from betty.prop import HasProps
from betty.requirements.plugin_service import PluginServiceRequirement
from betty.service import Service, ServiceManager
from betty.service_level import ResolvableServiceLevel, resolve_service_level
from betty.typing import Unreachable

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ty_extensions import Intersection

    from betty.machine_name import MachineName
    from betty.requirement import Requirement


class PluginServiceFactoryManager[
    OwnerT: ResolvableServiceLevelHasPluginServices,
    DefinitionT: PluginDefinition,
    GetServiceT,
    InitT,
](
    PluginServiceManager[
        OwnerT,
        GetServiceT,
        GetServiceT,
        Callable[[], GetServiceT],
        GetServiceT,
    ]
):
    """
    A plugin service factory manager.
    """


    def __init__(self, plugin_type: type[DefinitionT], /, *, auto: bool = True, new_service):
        super().__init__(self.new_service)
        self.plugin_type: Final[type[DefinitionT]] = plugin_type
        """
        The type of service plugin.
        """
        self.auto: Final[bool] = auto
        """
        Whether to automatically initialize plugins that declare themselves able to be enabled automatically.
        """

    @abstractmethod
    def new_service(self, owner: OwnerT, /) -> GetServiceT:
        """
        Create the new service value for the given service provider.
        """