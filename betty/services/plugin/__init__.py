"""
Service plugin management.
"""

from __future__ import annotations

from asyncio import gather
from collections.abc import Callable, Mapping, MutableSequence
from functools import partial
from itertools import chain
from typing import TYPE_CHECKING, Any, Final, Protocol, Self, final, overload, override

from betty.asyncio import LazyReAwaitable, ReAwaitable
from betty.classtools.class_var import ClassVars
from betty.collection.catalog import Catalog
from betty.collections.catalog.dict import FrozenDictCatalog
from betty.definition import ResolvableDefinition, resolve_definition
from betty.definition.cls import ClsDefinition
from betty.definition.id import ResolvableId, resolve_id
from betty.freezers.life_cycle import FrozenOnBootstrap
from betty.functools import LazyReCallable
from betty.life_cycle import Bootstrappable, Shutdownable
from betty.life_cycle.manage import ManagedLifeCycle
from betty.machine_name import MachineName
from betty.operator import Attr
from betty.plugin import PluginDefinition
from betty.prop import HasProps
from betty.requirement import Requirement
from betty.service import Service, ServiceManager, ServiceOrFactory
from betty.service_level import ResolvableServiceLevel, resolve_service_level
from betty.typing import Unreachable

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ty_extensions import Intersection

    from betty.plugin.factory import ManufacturablePlugin

type SupportPlugins = Iterable[ResolvableDefinition[PluginDefinition]]
type NewPlugin[OwnerT, DefinitionT: PluginDefinition, PluginT] = Callable[
    [OwnerT, DefinitionT], PluginT
]
type NewCollection[OwnerT, PluginT, NewT] = Callable[
    [OwnerT, Mapping[MachineName, PluginT]], NewT
]


# @todo Move this elsewhere?
def new_definition[OwnerT, DefinitionT: PluginDefinition](
    _owner: OwnerT, plugin: DefinitionT, /
) -> DefinitionT:
    """
    Resolve a plugin to its definition.
    """
    return plugin


# @todo Move this elsewhere?
def new_instance[OwnerT, DefinitionT: PluginDefinition, PluginT](
    owner: OwnerT,
    item: ManufacturablePlugin[DefinitionT, PluginManufacturerT, PluginT],
    /,
) -> ReAwaitable[PluginT]:
    """
    Create a new plugin instance service item from its init value.
    """
    services = resolve_service_level(
        owner,  # ty:ignore[invalid-argument-type]
    )

    async def _get_plugin() -> PluginT:
        plugin = await services.factory.new(
            item.cls if isinstance(item, ClsDefinition) else item  # ty: ignore[invalid-argument-type]
        )
        if isinstance(plugin, Bootstrappable | Shutdownable):
            await owner.life_cycle.bind(plugin)
        return plugin

    return LazyReAwaitable(_get_plugin)


# @todo Move this elsewhere?
type PluginServiceCatalog[DefinitionT: PluginDefinition, ItemT] = Catalog[
    MachineName, ResolvableId[DefinitionT], ItemT
]


# @todo Move this elsewhere?
def new_catalog[OwnerT, DefinitionT: PluginDefinition, PluginT](
    _owner: OwnerT, new: Mapping[MachineName, PluginT], /
) -> PluginServiceCatalog[DefinitionT, PluginT]:
    """
    Create a new catalog for a plugin collection service.
    """
    # @todo Sort items here, or elsewhere?
    return FrozenDictCatalog[MachineName, ResolvableId[DefinitionT], PluginT](
        new, key=resolve_id
    )


class _PluginServiceManagerRequester[
    DefinitionT: PluginDefinition,
    GetServiceT,
](Protocol):
    @overload
    def __call__(
        self, owner: HasPluginServices, *plugins: ResolvableDefinition[DefinitionT]
    ) -> None:
        pass

    @overload
    def __call__(
        self, *plugins: ResolvableDefinition[DefinitionT]
    ) -> PluginServiceRequest[DefinitionT, GetServiceT]:
        pass

    def __call__(self, *args):
        raise Unreachable


class _PluginServiceManagerRequirer[
    DefinitionT: PluginDefinition,
    GetServiceT,
](Protocol):
    @overload
    def __call__(
        self, owner: HasPluginServices, *plugins: ResolvableDefinition[DefinitionT]
    ) -> None:
        pass

    @overload
    def __call__(
        self, *plugins: ResolvableDefinition[DefinitionT]
    ) -> PluginServiceRequirement[DefinitionT, GetServiceT]:
        pass

    def __call__(self, *args):
        raise Unreachable


@final
class _PluginServiceRequesterGetter:
    def __get__[DefinitionT: PluginDefinition, GetServiceT](
        self,
        instance: PluginService[
            ResolvableServiceLevelHasPluginServices,
            DefinitionT,
            GetServiceT,
            Any,
        ],
        owner: Any,
    ) -> _PluginServiceManagerRequester[DefinitionT, GetServiceT]:
        return partial(PluginServiceRequest, instance)


@final
class _PluginServiceRequirerGetter:
    def __get__[DefinitionT: PluginDefinition, GetServiceT](
        self,
        instance: PluginService[
            ResolvableServiceLevelHasPluginServices,
            DefinitionT,
            GetServiceT,
            Any,
        ],
        owner: Any,
    ) -> _PluginServiceManagerRequirer[DefinitionT, GetServiceT]:
        return partial(PluginServiceRequirement, instance)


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

    # @todo Can we use the descriptors so that if they're called with the owner as the first arg (before any plugin definitions)
    # @todo we set these plugins as 'init' plugins, rather than returning a requirement?
    # @todo - Project.license.require(ProjectAuthor) -> return a requirement
    # @todo - Project.license.require(project, ProjectAuthor) -> set an init plugin
    # @todo Whatever we do, build it solely around the concept of requirements/requests.
    # @todo
    request: Final[_PluginServiceRequesterGetter] = _PluginServiceRequesterGetter()

    def __init__(
        self,
        new_service: ServiceOrFactory[OwnerT, ServiceT, FactoryServiceT],
        plugin_type: type[DefinitionT],
        /,
    ):
        super().__init__(new_service)
        self.plugin_type: Final[type[DefinitionT]] = plugin_type
        """
        The type of service plugin.
        """

    @final
    def __init_subclass__(cls) -> None:
        # @todo Will this even work at this stage? :)
        assert issubclass(cls, PluginService | PluginCollectionService)

    def __set_name__(self, owner: type[OwnerT], name: str):
        super().__set_name__(owner, name)
        # @todo Should this allow any old requirement?
        # @todo Or just some specific values, such as InitT?
        self._requires = Attr[OwnerT, MutableSequence[Requirement]](
            f"_plugin_service_requires_{self.ownership.name}"
        )

    @override
    def pre_init_owner(self, owner: OwnerT, /) -> None:
        super().pre_init_owner(owner)
        self._requires.set(owner, [])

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
    def __get_init_plugins(
        self, owner: OwnerT, /
    ) -> MutableSequence[InitT | ResolvableDefinition[DefinitionT]]:
        return self._requires.get(owner)

    @final
    def get_init_plugins(
        self, owner: OwnerT, /
    ) -> Iterable[InitT | ResolvableDefinition[DefinitionT]]:
        """
        Get the initial plugins for the given service provider.
        """
        return self.__get_init_plugins(owner)

    @final
    async def init_plugins(
        self,
        owner: OwnerT,
        /,
        *plugins: InitT | ResolvableDefinition[DefinitionT],
    ) -> None:
        """
        Initialize the plugins.
        """
        setattr(
            owner,
            f"_plugin_service_plugins_{self.ownership.name}",
            tuple(await self.prepare_plugins(owner, *plugins)),
        )

    @final
    def get_plugins(
        self, owner: OwnerT, /
    ) -> Sequence[InitT | ResolvableDefinition[DefinitionT]]:
        """
        Get the initialized plugins.
        """
        owner.assert_bootstrapped()
        return getattr(owner, f"_plugin_service_plugins_{self.ownership.name}")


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

    require: Final[_PluginServiceRequirerGetter] = _PluginServiceRequirerGetter()

    def __init__(
        self,
        plugin_type: type[DefinitionT],
        /,
        *,
        new: NewPlugin[OwnerT, DefinitionT, GetServiceT] = new_definition,
    ):
        super().__init__(self._new_service, plugin_type)
        self._new = new
        self._optional = False

    def _new_service(self, owner: OwnerT, /) -> GetServiceT:
        # @todo How DO we get the plugin? And remember that 'init' plugins must also be able to be random shit,
        # @todo like PluginManufacturer
        return self._new(owner, get_plugin(owner))

    def new[NewGetServiceT](
        self, new: NewPlugin[OwnerT, DefinitionT, NewGetServiceT], /
    ) -> PluginService[OwnerT, DefinitionT, NewGetServiceT, InitT]:
        """
        Create a new service like this one, but with the given plugin factory.
        """
        return type(self)(self.plugin_type, new=new)

    @property
    def optional(self) -> PluginService[OwnerT, DefinitionT, GetServiceT | None, InitT]:
        """
        Return a new service like this one, but that allows ``None``.
        """
        new = type(self)(self.plugin_type, new=self._factory_uh_oooooh_to_do)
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

    # @todo Can we add a max number of plugins?
    require: Final[_PluginServiceRequirerGetter] = _PluginServiceRequirerGetter()

    def __init__(
        self,
        plugin_type: type[DefinitionT],
        /,
        *,
        auto: bool = True,
        new: NewPlugin[OwnerT, DefinitionT, GetServiceT] = new_definition,
        new_collection: NewCollection[OwnerT, DefinitionT, GetServiceT] = new_catalog,
    ):
        super().__init__(self._new_service, plugin_type)
        # @todo Add requests for all available auto plugins somewhere
        self._auto = auto
        self._new = new
        self._new_collection = new_collection

    def _new_service(self, owner: OwnerT, /) -> GetServiceT:
        # @todo How DO we get the plugin? And remember that 'init' plugins must also be able to be random shit,
        # @todo like PluginManufacturer
        return self._new_collection(owner, get_plugins(owner))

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
                    for init_plugin in service.get_init_plugins(self)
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
