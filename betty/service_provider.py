"""
The service provider API.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, final, override

from betty.definition import HasDefinition
from betty.definition.cls import ClsDefinition
from betty.definition.human_facing import HumanFacingDefinition
from betty.localizables.gettext import _, ngettext
from betty.plugin import PluginDefinition, PluginTypeDefinition
from betty.plugin.factory import (
    ManufacturablePlugin,
    PluginManufacturer,
    PluginManufacturerDefinition,
    ResolvablePluginManufacturer,
)
from betty.service_level import ServiceContainer, ServiceLevel

if TYPE_CHECKING:
    from collections.abc import Iterable

    from betty.localizer import AnyLocalizable
    from betty.machine_name import ResolvableMachineName
    from betty.requirement import Requires


class ServiceProvider[ServiceLevelT: ServiceLevel = ServiceLevel](
    ServiceContainer, HasDefinition["ServiceProviderDefinition"]
):
    """
    Integrate custom services with a :py:class:`service level <betty.service_level.ServiceLevel>`.
    """

    def __init__(self, *args: Any, services: ServiceLevelT, **kwargs: Any):
        super().__init__(*args, **kwargs)
        self.__services = services

    @final
    @override
    @property
    def level(self) -> ServiceLevelT:
        return self.__services

    @final
    @override
    @property
    def levels(self) -> Iterable[ServiceLevel]:
        yield from self.__services.levels


@final
@PluginTypeDefinition(
    "service-provider",
    label=_("Service provider"),
    label_plural=_("Service providers"),
    label_countable=ngettext("{count} service provider", "{count} service providers"),
)
class ServiceProviderDefinition(
    HumanFacingDefinition, ClsDefinition[ServiceProvider], PluginDefinition
):
    """
    .. plugin_type:: service-provider.
    """

    def __init__(
        self,
        service_provider_id: ResolvableMachineName,
        *,
        label: AnyLocalizable,
        auto: bool = False,
        description: AnyLocalizable | None = None,
        requires: Requires = (),
    ):
        super().__init__(
            service_provider_id,
            auto=auto,
            label=label,
            description=description,
            requires=requires,
        )


@final
@PluginManufacturerDefinition(ServiceProviderDefinition)
class ServiceProviderManufacturer(
    PluginManufacturer[ServiceProviderDefinition, ServiceProvider]
):
    """
    The service provider manufacturer.
    """


type ResolvableServiceProviderManufacturer = ResolvablePluginManufacturer[
    ServiceProviderDefinition, ServiceProviderManufacturer
]


type ManufacturableServiceProvider = ManufacturablePlugin[
    ServiceProviderDefinition, ServiceProviderManufacturer, ServiceProvider
]
