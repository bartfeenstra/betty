"""
Plugin services.
"""

from __future__ import annotations

from abc import abstractmethod
from asyncio import gather
from collections.abc import Callable, Mapping, MutableMapping, MutableSet
from itertools import chain
from typing import TYPE_CHECKING, Any, Final, Self, final, overload, override

from betty.classtools.class_var import ClassVars
from betty.definition import ResolvableDefinition, resolve_definition
from betty.definition.id import resolve_id
from betty.freezers.life_cycle import FrozenOnBootstrap
from betty.functools import LazyReCallable
from betty.life_cycle.manage import ManagedLifeCycle
from betty.machine_name import MachineName
from betty.operator import Attr
from betty.plugin import PluginDefinition
from betty.prop import HasProps
from betty.requirements.plugin_service import (
    PluginServiceDependency,
    PluginServiceRequest,
    PluginServiceRequirement,
)
from betty.service import Service, ServiceManager
from betty.service_level import ResolvableServiceLevel, resolve_service_level
from betty.services.plugin.catalog import new_catalog

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ty_extensions import Intersection

    from betty.requirement import Requirement

type SupportPlugins = Iterable[ResolvableDefinition[PluginDefinition]]
type NewPlugin[OwnerT, DefinitionT: PluginDefinition, PluginT] = Callable[
    [OwnerT, DefinitionT], PluginT
]
type NewCollection[OwnerT, PluginT, NewT] = Callable[
    [OwnerT, Mapping[MachineName, PluginT]], NewT
]


def new_definition[OwnerT, DefinitionT: PluginDefinition](
    _owner: OwnerT, plugin: DefinitionT, /
) -> DefinitionT:
    """
    Resolve a plugin to its definition.
    """
    return plugin


@final
class _PluginServiceDepender[
    OwnerT: ResolvableServiceLevelHasPluginServices,
    DefinitionT: PluginDefinition,
    GetServiceT,
    InitT,
]:
    def __init__(
        self,
        add_dependency: Callable[[OwnerT, Iterable[InitT]], None],
        new_dependency: Callable[[Iterable[InitT]], PluginServiceDependency],
    ):
        self._add_dependency = add_dependency
        self._new_dependency = new_dependency

    @overload
    def __call__(self, owner: OwnerT, *plugins: InitT) -> None:
        pass

    @overload
    def __call__(
        self, *plugins: InitT
    ) -> PluginServiceDependency[DefinitionT, GetServiceT]:
        pass

    def __call__(self, *args):
        if args and isinstance(args[0], HasPluginServices):
            owner = args[0]
            plugins = args[1:]
            self._add_dependency(owner, plugins)
        else:
            return self._new_dependency(args)
        return None


@final
class _PluginServiceRequirerGetter:
    def __get__[
        OwnerT: ResolvableServiceLevelHasPluginServices,
        DefinitionT: PluginDefinition,
        GetServiceT,
    ](
        self,
        instance: PluginService[OwnerT, DefinitionT, GetServiceT, Any],
        owner: Any,
    ) -> _PluginServiceDepender[OwnerT, DefinitionT, GetServiceT]:
        return _PluginServiceDepender(instance, PluginServiceRequest)


class PluginServiceManager[
    OwnerT: ResolvableServiceLevelHasPluginServices,
    DefinitionT: PluginDefinition,
    GetServiceT,
    InitT,
](
    ServiceManager[
        OwnerT,
        GetServiceT,
        GetServiceT,
        Callable[[], GetServiceT],
        GetServiceT,
    ]
):
    """
    A manager for a services that uses plugins.
    """

    request: Final[_PluginServiceDependenderGetter] = _PluginServiceDependenderGetter(
        PluginServiceRequest
    )
    require: Final[_PluginServiceDependenderGetter] = _PluginServiceDependenderGetter(
        PluginServiceRequirement
    )

    def __init__(
        self,
        plugin_type: type[DefinitionT],
        /,
        *,
        new: NewPlugin[OwnerT, DefinitionT, GetServiceT] = new_definition,
        # @todo Add a type alias for resolvers once we've confirmed they work.
        resolve: Callable[[InitT], MachineName] = resolve_id,
    ):
        super().__init__(self._new_service, plugin_type)
        self._new = new
        self._resolve = resolve
        self.plugin_type: Final[type[DefinitionT]] = plugin_type
        """
        The type of service plugin.
        """

    @abstractmethod
    def _new_service(self, owner: OwnerT, /) -> GetServiceT:
        pass

    def __set_name__(self, owner: type[OwnerT], name: str):
        super().__set_name__(owner, name)
        self._inits = Attr[OwnerT, MutableMapping[MachineName, InitT]](
            f"_plugin_service_inits_{self.ownership.name}"
        )
        self._requests = Attr[OwnerT, MutableSet[MachineName]](
            f"_plugin_service_requests_{self.ownership.name}"
        )
        self._requirements = Attr[OwnerT, MutableSet[MachineName]](
            f"_plugin_service_requirements_{self.ownership.name}"
        )

    @override
    def pre_init_owner(self, owner: OwnerT, /) -> None:
        super().pre_init_owner(owner)
        self._inits.set(owner, {})
        self._requests.set(owner, set())
        self._requirements.set(owner, set())

    # @todo Move to factories
    @final
    @override
    def _new_service_getter(self, owner: OwnerT, /) -> Callable[[], GetServiceT]:
        def plugin_service_manager_getter() -> GetServiceT:
            new_service = self._get_service_or_factory(owner)
            if isinstance(new_service, Service):
                return new_service.service
            return new_service(owner)

        return LazyReCallable(plugin_service_manager_getter)

    @final
    @override
    def _get_service(self, service: Callable[[], GetServiceT], /) -> GetServiceT:
        return service()


@final
class PluginService[
    OwnerT: ResolvableServiceLevelHasPluginServices,
    DefinitionT: PluginDefinition,
    GetServiceT,
    InitT,
](PluginServiceManager[OwnerT, DefinitionT, GetServiceT, InitT]):
    """
    A service that uses a single plugin.
    """

    def __init__(
        self,
        plugin_type: type[DefinitionT],
        /,
        *,
        new: NewPlugin[OwnerT, DefinitionT, GetServiceT] = new_definition,
        resolve: Callable[[InitT], MachineName] = resolve_id,
    ):
        super().__init__(plugin_type, new=new, resolve=resolve)
        self._optional = False

    @override
    def _new_service(self, owner: OwnerT, /) -> GetServiceT:
        # @todo How DO we get the plugin? And remember that 'init' plugins must also be able to be random shit,
        # @todo like PluginManufacturer
        # return self._new(owner, get_plugin(owner))
        raise NotImplementedError

    def new[NewGetServiceT](
        self, new: NewPlugin[OwnerT, DefinitionT, NewGetServiceT], /
    ) -> PluginService[OwnerT, DefinitionT, NewGetServiceT, InitT]:
        """
        Create a new service like this one, but with the given plugin factory.
        """
        return type(self)(self.plugin_type, new=new, resolve=self._resolve)

    @property
    def optional(self) -> PluginService[OwnerT, DefinitionT, GetServiceT | None, InitT]:
        """
        Return a new service like this one, but that allows ``None``.
        """
        new = type(self)(
            self.plugin_type, new=self._factory_uh_oooooh_to_do, resolve=self._resolve
        )
        new._optional = True
        return new


@final
class PluginCollectionService[
    OwnerT: ResolvableServiceLevelHasPluginServices,
    DefinitionT: PluginDefinition,
    GetServiceT,
    GetServiceItemT,
    InitT,
](PluginServiceManager[OwnerT, DefinitionT, GetServiceT, InitT]):
    """
    A service that uses a collection of plugins.
    """

    def __init__(
        self,
        plugin_type: type[DefinitionT],
        /,
        *,
        auto: bool = False,
        new: NewPlugin[OwnerT, DefinitionT, GetServiceT] = new_definition,
        new_collection: NewCollection[OwnerT, DefinitionT, GetServiceT] = new_catalog,
        resolve: Callable[[InitT], MachineName] = resolve_id,
    ):
        super().__init__(plugin_type, new=new, resolve=resolve)
        # @todo Add requests for all available auto plugins somewhere
        self._auto = auto
        self._new_collection = new_collection

    @override
    def _new_service(self, owner: OwnerT, /) -> GetServiceT:
        # @todo How DO we get the plugin? And remember that 'init' plugins must also be able to be random shit,
        # @todo like PluginManufacturer
        # return self._new_collection(owner, get_plugins(owner))
        raise NotImplementedError

    def new[NewGetServiceT](
        self, new: NewPlugin[OwnerT, DefinitionT, GetServiceT], /
    ) -> PluginCollectionService[
        OwnerT, DefinitionT, NewGetServiceT, GetServiceItemT, InitT
    ]:
        """
        Create a new service like this one, but with the given plugin factory.
        """
        return type(self)(
            self.plugin_type,
            auto=self._auto,
            new=new,
            new_collection=self._new_collection,
            resolve=self._resolve,
        )

    def new_collection(
        self, new_collection: NewCollection[OwnerT, DefinitionT, GetServiceT], /
    ) -> PluginCollectionService:
        """
        Create a new service like this one, but with the given collection factory.
        """
        return type(self)(
            self.plugin_type,
            auto=self._auto,
            new=self._new,
            new_collection=new_collection,
            resolve=self._resolve,
        )


class HasPluginServices(FrozenOnBootstrap, HasProps, ManagedLifeCycle):
    """
    A plugin service provider.
    """

    def __init__(
        self: Intersection[Self, ResolvableServiceLevel],
        *args: Any,
        support_plugins: SupportPlugins = (),
        **kwargs: Any,
    ):
        super().__init__(*args, **kwargs)
        self._services = resolve_service_level(self)
        self._support_plugins: Sequence[PluginDefinition] = tuple(
            map(resolve_definition, support_plugins)
        )
        self.life_cycle.on_bootstrap(self.__initialize)

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        cls.plugin_services = ClassVars(cls, PluginServiceManager)

    async def __initialize(self: Intersection[Self, ResolvableServiceLevel]) -> None:
        init_plugins = chain(
            *await gather(*[
                *(
                    self.__collect_init_plugin(service, init_plugin)
                    for service in self.plugin_services
                    for init_plugin in service.get_dependencies(self)
                ),
                self.__collect_auto_plugins(),
                *(
                    self.__collect_plugin_requirements(
                        type(supported_plugin), supported_plugin.id
                    )
                    for supported_plugin in self._support_plugins
                ),
            ])
        )
        service_init_plugins = {service: [] for service in self.plugin_services}
        for service, plugin in init_plugins:
            service_init_plugins[service].append(plugin)
        await gather(*[
            service.init_plugins(self, *plugins)
            for service, plugins in service_init_plugins.items()
        ])

    async def __collect_init_plugin[InitT](
        self,
        service: PluginServiceManager[
            ResolvableServiceLevelHasPluginServices, PluginDefinition, Any, InitT
        ],
        init_plugin: InitT,
    ) -> Iterable[tuple[PluginServiceManager, Any]]:
        plugin = await self._services.plugins[service.plugin_type][
            service.resolve_init_plugin_id(init_plugin)
        ]
        return (
            (service, init_plugin),
            *chain(*await gather(*map(self.__collect_requirement, plugin.requires))),
        )

    async def __collect_auto_plugins(
        self,
    ) -> Iterable[tuple[PluginServiceManager, PluginDefinition]]:
        return chain(*[
            (
                (service, plugin),
                *await self.__collect_plugin_requirements(type(plugin), plugin.id),
            )
            for service in self.plugin_services
            if service.auto
            async for plugin in self._services.plugins[service.plugin_type]
            if plugin.auto
        ])

    async def __collect_plugin_requirements(
        self, plugin_type: type[PluginDefinition], plugin_id: MachineName
    ) -> Iterable[tuple[PluginServiceManager, PluginDefinition]]:
        plugin = await self._services.plugins[plugin_type][plugin_id]
        return chain(*await gather(*map(self.__collect_requirement, plugin.requires)))

    async def __collect_requirement(
        self, requirement: Requirement
    ) -> Iterable[tuple[PluginServiceManager, PluginDefinition]]:
        if isinstance(requirement, PluginServiceRequirement):
            return (
                *[(requirement.service, plugin) for plugin in requirement.plugins],
                *chain(
                    *await gather(*[
                        self.__collect_plugin_requirements(
                            requirement.service.plugin_type, plugin.id
                        )
                        for plugin in requirement.plugins
                    ])
                ),
            )
        return ()


type ResolvableServiceLevelHasPluginServices = Intersection[
    ResolvableServiceLevel, HasPluginServices
]
