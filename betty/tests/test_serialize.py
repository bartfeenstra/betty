__lazy_modules__ = {"betty.media_type", "betty.portable", "pytest"}

from typing import override

import pytest

from betty.media_type import MediaType
from betty.portable import PortableData
from betty.serialize import (
    SerializationError,
    Serializer,
    SerializerDefinition,
    serializer_for,
)


class _Serializer(Serializer):
    @override
    def load(self, serialized: str, /) -> PortableData:
        return None  # pragma: nocover

    @override
    def dump(self, portable: PortableData, /) -> str:
        return ""  # pragma: nocover


@SerializerDefinition("one", label="One")
class SerializerOne(_Serializer):
    @override
    @classmethod
    def media_type(cls) -> MediaType:
        return MediaType("text/x.betty.test.one", extensions=[".one"])


def test_serializer_for__with_supported_type() -> None:
    serializer = SerializerOne()
    assert serializer_for([serializer], ".one") is serializer


def test_serializer_for_with_unsupported_type() -> None:
    with pytest.raises(SerializationError):
        serializer_for([], ".unknown")
