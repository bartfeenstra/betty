__lazy_modules__ = {"betty.serialize", "betty.serializers.json", "pytest"}

import pytest

from betty.serialize import SerializationError
from betty.serializers.json import Json


class TestJson:
    def test_load__with_invalid_dump(self) -> None:
        with pytest.raises(SerializationError):
            Json().load("InvalidJson")

    def test_load__with_valid_dump(self) -> None:
        sut = Json()
        portable = sut.load('{"hello": [123, "World!"]}')
        expected = {"hello": [123, "World!"]}
        assert portable == expected

    def test_dump(self) -> None:
        sut = Json()
        serialized = sut.dump({"hello": [123, "World!"]})
        assert (
            serialized
            == """
{
  "hello": [
    123,
    "World!"
  ]
}
""".strip()
        )
