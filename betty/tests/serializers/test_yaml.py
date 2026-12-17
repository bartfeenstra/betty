__lazy_modules__ = {"betty.serialize", "betty.serializers.yaml", "pytest"}

import pytest

from betty.serialize import SerializationError
from betty.serializers.yaml import Yaml


class TestYaml:
    def test_load__with_invalid_dump(self) -> None:
        with pytest.raises(SerializationError):
            Yaml().load(": :InvalidYaml: :")

    def test_load__with_valid_dump(self) -> None:
        sut = Yaml()
        serialized = "hello:\n- 123\n- World!\n"
        portable = sut.load(serialized)
        expected = {"hello": [123, "World!"]}
        assert expected == portable

    def test_dump(self) -> None:
        sut = Yaml()
        serialized = sut.dump({"hello": [123, "World!"]})
        assert serialized == "hello:\n- 123\n- World!\n"
