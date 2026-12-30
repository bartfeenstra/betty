__lazy_modules__ = {
    "betty.definition.id",
    "betty.service_provider",
    "betty.service_providers.raspberry_mint",
    "collections.abc",
}

from collections.abc import Iterable

from betty.definition.id import ResolvableId
from betty.service_provider import ServiceProviderDefinition
from betty.service_providers.raspberry_mint import RaspberryMint
from betty.test.service_providers.maps import MapsTestMixin


@MapsTestMixin
class TestMaps:
    @classmethod
    def get_other_extensions(cls) -> Iterable[ResolvableId[ServiceProviderDefinition]]:
        return (RaspberryMint,)
