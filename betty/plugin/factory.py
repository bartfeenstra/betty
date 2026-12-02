"""
Plugin factories.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.definition.cls",
    "betty.definition.id",
    "betty.localizables.markup",
    "betty.sample",
    "betty.services.plugin.discovery",
}

from typing import TYPE_CHECKING, Final, Self, final, override

from typing_extensions import disjoint_base, sentinel

from betty.assertions.if_else import assert_if_else
from betty.assertions.mapping import assert_mapping
from betty.assertions.record import Field, assert_record
from betty.attrs.machine_name import new_machine_name_attr
from betty.attrs.owner import OwnerAttr
from betty.data import Data, DataDefinition
from betty.datas.aggregate.record.object import Object, ObjectDefinition
from betty.definition.cls import ClsDefinition
from betty.definition.id import ResolvableId, resolve_id
from betty.exception import HumanFacingException
from betty.factory import DataManufacturable, FactoryError
from betty.freezers.init import FrozenOnInit
from betty.localizables.gettext import _
from betty.localizables.markup import Quote
from betty.machine_name import MachineName
from betty.pipeline import Inlet
from betty.portable import (
    ImmutablePortableData,
    KeyedPorter,
    PortableData,
    freeze_portable_data,
)
from betty.sample import Sample, Samples, Size
from betty.services.plugin.discovery import HasPluginDiscovery

if TYPE_CHECKING:
    from ty_extensions import Intersection

    from betty.plugin import PluginDefinition
    from betty.service import ServiceLevel


class PluginManufacturerError(HumanFacingException, FactoryError):
    """
    Raised when a plugin manufacturer could not create a new plugin instance.
    """


NoPluginData = sentinel("NoPluginData")


@disjoint_base
class PluginManufacturer[DefinitionT: PluginDefinition, PluginT](
    FrozenOnInit, Object["PluginManufacturerDefinition"]
):
    """
    Configure a single plugin instance.
    """

    plugin_id = new_machine_name_attr()
    """
    The plugin ID.
    """

    plugin_data = OwnerAttr(
        DataDefinition[Data | ImmutablePortableData | NoPluginData](label=_("Data"))
    ).setter(
        lambda data: (
            data
            if data is NoPluginData or isinstance(data, Data)
            else freeze_portable_data(data)
        )
    )
    """
    Get the plugin's own data.
    """

    @final
    def __init__(
        self,
        plugin: ResolvableId[DefinitionT],
        data: Data | PortableData | NoPluginData = NoPluginData,
        /,
    ):
        super().__init__()
        self.plugin_id = resolve_id(plugin)
        self.plugin_data = data

    @final
    def __hash__(self):
        return hash((
            self.definition.plugin_type,
            self.plugin_id,
            freeze_portable_data(PluginManufacturerPorter._dump_data(self.plugin_data))
            if isinstance(self.plugin_data, Data)
            else self.plugin_data,
        ))

    @final
    @override
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, type(self)):
            return NotImplemented
        return hash(self) == hash(other)

    @final
    async def __call__(self, services: ServiceLevel, /) -> PluginT:
        """
        Create a new instance of the configured plugin.
        """
        assert isinstance(services, HasPluginDiscovery)
        plugin_cls = (
            await services.plugins[self.definition.plugin_type][self.plugin_id]
        ).cls
        if self.plugin_data is NoPluginData:
            return await services.factory.new(plugin_cls)
        if not issubclass(plugin_cls, DataManufacturable):
            raise PluginManufacturerError(
                _(
                    "{plugin_type} {plugin} is not configurable, but configuration was given."
                ).format(
                    plugin_type=self.definition.label,
                    plugin=Quote(self.plugin_id),
                )
            )
        plugin_data = self.plugin_data
        if not isinstance(plugin_data, Data):
            plugin_data = plugin_cls.new_data_cls().definition.porter.load(plugin_data)
        return await plugin_cls.new(services, plugin_data)

    @final
    @classmethod
    def resolve(
        cls, manufacturer: ResolvablePluginManufacturer[DefinitionT, Self]
    ) -> Self:
        """
        Resolve a value to a plugin manufacturer.
        """
        if isinstance(manufacturer, cls):
            return manufacturer
        return cls(
            resolve_id(
                manufacturer,  # ty: ignore[invalid-argument-type]
            )
        )


@final
class PluginManufacturerPorter[PluginManufacturerT: PluginManufacturer](
    KeyedPorter[PluginManufacturerT]
):
    """
    Port :py:class:`betty.plugin.factory.PluginManufacturer` to portable data.
    """

    def __init__(self, cls: type[PluginManufacturerT]):
        self._cls = cls

    _load = assert_if_else(
        Inlet(MachineName.definition.porter.load)
        | (lambda plugin_id: {"plugin": plugin_id}),
        assert_record(
            Field("plugin", MachineName.definition.porter.load),
            Field("data", optional=True),
        ),
    )

    @override
    def load(self, data: PortableData, /) -> PluginManufacturerT:
        record = self._load(data)
        return self._cls(record["plugin"], record.get("data", NoPluginData))

    _load_keyed = assert_mapping()

    @override
    def load_keyed(self, key: str, data: PortableData, /) -> PluginManufacturerT:
        return self.load({**self._load_keyed(data), "plugin": key})

    @classmethod
    def _dump_data(cls, configuration: Data | PortableData) -> PortableData:
        if isinstance(configuration, Data):
            return configuration.definition.porter.dump(configuration)
        return configuration

    @override
    def dump(self, data: PluginManufacturerT, /) -> PortableData:
        plugin_data = data.plugin_data
        if plugin_data is NoPluginData:
            return data.plugin_id
        return {
            "plugin": data.plugin_id,
            "data": self._dump_data(plugin_data),
        }

    @override
    def dump_keyed(self, data: PluginManufacturerT, /) -> tuple[str, PortableData]:
        return (
            data.plugin_id,
            {}
            if data.plugin_data is NoPluginData
            else {"data": self._dump_data(data.plugin_data)},
        )


@final
class PluginManufacturerDefinition[DefinitionT: PluginDefinition, PluginT](
    ObjectDefinition[PluginManufacturer[DefinitionT, PluginT]]
):
    """
    Define a plugin manufacturer.
    """

    def __init__(
        self, plugin_type: type[Intersection[DefinitionT, ClsDefinition[PluginT]]], /
    ):
        super().__init__(
            label=plugin_type.definition.label,
            porter=lambda definition: PluginManufacturerPorter(definition.cls),
            samples=lambda definition: Samples(
                Sample(
                    lambda: definition.cls("my-first-plugin-id"),
                    label="Minimal",
                    size=Size.MINIMAL,
                ),
                Sample(
                    lambda: definition.cls(
                        "my-first-plugin-id",
                        {
                            "configuration-key": "configuration-value",
                        },
                    ),
                    label="Full",
                    size=Size.FULL,
                ),
            ),
        )
        self.plugin_type: Final[type[PluginDefinition]] = plugin_type


type ResolvablePluginManufacturer[
    DefinitionT: PluginDefinition,
    PluginManufacturerT: PluginManufacturer,
] = ResolvableId[Intersection[DefinitionT, ClsDefinition]] | PluginManufacturerT


type ManufacturablePlugin[
    DefinitionT: Intersection[PluginDefinition, ClsDefinition],
    PluginManufacturerT: PluginManufacturer,
    PluginT,
] = ResolvablePluginManufacturer[DefinitionT, PluginManufacturerT] | PluginT
