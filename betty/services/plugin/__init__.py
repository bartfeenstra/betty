"""
Service plugin management.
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
from betty.service import Service, ServiceManager, ServiceOrFactory
from betty.service_level import ResolvableServiceLevel, resolve_service_level
from betty.typing import Unreachable

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ty_extensions import Intersection

    from betty.machine_name import MachineName
    from betty.requirement import Requirement

type SupportPlugins = Iterable[ResolvableDefinition[PluginDefinition]]


class _PluginServiceRequirementPlugins[
    DefinitionT: PluginDefinition,
    GetServiceT,
](Protocol):
    def __call__(
        self, *plugins: ResolvableDefinition[DefinitionT]
    ) -> PluginServiceRequirement[DefinitionT, GetServiceT]:
        raise Unreachable


@final
class _PluginServiceRequirementGetter:
    def __get__[DefinitionT: PluginDefinition, GetServiceT](
        self,
        instance: PluginService[
            ResolvableServiceLevelHasPluginServices,
            DefinitionT,
            GetServiceT,
            Any,
        ],
        owner: Any,
    ) -> _PluginServiceRequirementPlugins[DefinitionT, GetServiceT]:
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
    # @todo Can we use the descriptors so that if they're called with the owner as the first arg (before any plugin definitions)
    # @todo we set these plugins as 'init' plugins, rather than returning a requirement?
    # @todo - Project.license.require(ProjectAuthor) -> return a requirement
    # @todo - Project.license.require(project, ProjectAuthor) -> set an init plugin
    # @todo Whatever we do, build it solely around the concept of requirements/requests.
    # @todo
    request: Final[_PluginServiceManagerRequestGetter] = (
        _PluginServiceManagerRequestGetter()
    )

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
        # @todo Will this work at this stage? :)
        assert issubclass(cls, PluginService | PluginCollectionService)

    @override
    def pre_init_owner(self, owner: OwnerT, /) -> None:
        super().pre_init_owner(owner)
        setattr(owner, f"_plugin_service_init_plugins_{self.ownership.name}", [])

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
        return getattr(owner, f"_plugin_service_init_plugins_{self.ownership.name}")

    @final
    def get_init_plugins(
        self, owner: OwnerT, /
    ) -> Iterable[InitT | ResolvableDefinition[DefinitionT]]:
        """
        Get the initial plugins for the given service provider.
        """
        return self.__get_init_plugins(owner)

    @final
    def add_init_plugins(
        self,
        owner: OwnerT,
        /,
        *plugins: InitT | ResolvableDefinition[DefinitionT],
    ) -> None:
        """
        Add one or more plugins to initialize.
        """
        owner.assert_not_bootstrapped()
        self.__get_init_plugins(owner).extend(plugins)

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

    async def prepare_plugins(
        self,
        owner: OwnerT,
        /,
        *plugins: InitT | ResolvableDefinition[DefinitionT],
    ) -> Iterable[InitT | ResolvableDefinition[DefinitionT]]:
        """
        Prepare the init plugins before the service is initialized.

        Perform actions such as validation or ordering here.
        """
        # Deduplicate init plugins, where later ones override earlier ones.
        return {
            self.resolve_init_plugin_id(plugin): plugin for plugin in plugins
        }.values()

    @final
    def get_plugins(
        self, owner: OwnerT, /
    ) -> Sequence[InitT | ResolvableDefinition[DefinitionT]]:
        """
        Get the initialized plugins.
        """
        owner.assert_bootstrapped()
        return getattr(owner, f"_plugin_service_plugins_{self.ownership.name}")

    @abstractmethod
    def resolve_init_plugin_id(
        self, plugin: InitT | ResolvableDefinition[DefinitionT], /
    ) -> MachineName:
        """
        Resolve a service plugin definition to its plugin ID.
        """


# @todo Move this
def new_definition():
    return resolve_definition(self.get_plugins(owner)[0])


# @todo Move this
def new_instance():
    raise NotImplementedError


@final
class PluginService[
    OwnerT: ResolvableServiceLevelHasPluginServices,
    DefinitionT: PluginDefinition,
    GetServiceT,
    InitT,
](PluginServiceManager[OwnerT, DefinitionT, GetServiceT, InitT]):
    require: Final[_PluginServiceRequirementGetter] = _PluginServiceRequirementGetter()

    def __init__(
        self,
        plugin_type: type[DefinitionT],
        /,
        *,
        new: ServiceOrFactory[OwnerT, ServiceT, FactoryServiceT] = new_definition,
    ):
        super().__init__(new, plugin_type)

    def new[NewGetServiceT](
        self, new: ServiceOrFactory[OwnerT, ServiceT, FactoryServiceT], /
    ) -> PluginService[OwnerT, DefinitionT, NewGetServiceT, InitT]:
        return type(self)(self.plugin_type, new)


@final
class PluginCollectionService[
    OwnerT: ResolvableServiceLevelHasPluginServices,
    DefinitionT: PluginDefinition,
    GetServiceT,
    InitT,
](PluginServiceManager[OwnerT, DefinitionT, GetServiceT, InitT]):
    require: Final[_PluginCollectionServiceRequirementGetter] = (
        _PluginCollectionServiceRequirementGetter()
    )

    def __init__(
        self,
        plugin_type: type[DefinitionT],
        /,
        *,
        auto: bool = True,
        new_collection: ServiceOrFactory[
            OwnerT, ServiceT, FactoryServiceT
        ] = new_catalog,
        new_item=new_definition,
    ):
        # @todo `new_service` should perhaps not be a regular factory, but a callable that accepts the service and the
        # @todo initialized items as two args?
        super().__init__(self._new_service, plugin_type)
        self._auto = auto
        self._new_collection = new_collection
        self._new_item = new_item

    def _new_service(self) -> GetServiceT:
        raise NotImplementedError

    def new_collection(self, new_collection, /) -> PluginCollectionService:
        return type(self)(
            self.plugin_type,
            auto=self._auto,
            new_collection=new_collection,
            new_item=self._new_item,
        )

    def new_item(self, new_item, /) -> PluginCollectionService:
        return type(self)(
            self.plugin_type,
            auto=self._auto,
            new_collection=self._new_collection,
            new_item=new_item,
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
