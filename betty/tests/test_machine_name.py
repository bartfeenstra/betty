__lazy_modules__ = {"betty.exception", "betty.machine_name", "typing"}

from typing import Any

import pytest

from betty.exception import HumanFacingException
from betty.machine_name import InvalidMachineName, MachineName
from betty.test_utils.machine_name import invalid_machine_names, valid_machine_names


class TestMachineName:
    def test___init____without_value(self) -> None:
        sut = MachineName()
        assert len(sut) == 36
        assert not sut.persistent

    @pytest.mark.parametrize("machine_name", valid_machine_names)
    def test___init____with_valid_value(self, machine_name: str) -> None:
        sut = MachineName(machine_name)
        assert sut == machine_name
        assert sut.persistent

    @pytest.mark.parametrize("machine_name", invalid_machine_names)
    def test___init____with_invalid_value(self, machine_name: str) -> None:
        with pytest.raises(InvalidMachineName):
            MachineName(machine_name)

    @pytest.mark.parametrize("machine_name", valid_machine_names)
    def test_load(self, machine_name: str) -> None:
        sut = MachineName.definition.porter.load(machine_name)
        assert sut == machine_name
        assert sut.persistent

    @pytest.mark.parametrize(
        "machine_name", [*invalid_machine_names, {}, None, True, 123]
    )
    def test_load__with_invalid_value(self, machine_name: Any) -> None:
        with pytest.raises(HumanFacingException):
            MachineName.definition.porter.load(machine_name)

    @pytest.mark.parametrize("machine_name", valid_machine_names)
    def test_dump(self, machine_name: str) -> None:
        sut = MachineName(machine_name)
        assert MachineName.definition.porter.dump(sut) == machine_name

    @pytest.mark.parametrize(
        ("expected", "source"),
        [
            # Sources that can be used verbatim.
            ("0123456789", "0123456789"),
            ("abc", "abc"),
            # Sources with leading or trailing hyphens.
            ("abc", "-abc"),
            ("abc", "abc-"),
            ("abc", "-abc-"),
            # Sources with leading or trailing hyphens after transforming disallowed characters.
            ("abc", "#abc"),
            ("abc", "abc#"),
            ("abc", "#abc#"),
            # Sources with sequences of hyphens.
            ("a-b", "a--b"),
            ("a-b", "a---------b"),
            # Sources with sequences of hyphens after transforming disallowed characters.
            ("a-b", "a##b"),
            ("a-b", "a#########b"),
            # Source exceeds 250 characters.
            (
                "machinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachi",
                "machinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachinemachin",
            ),
            # Sources without usable characters.
            (None, ""),
            (None, "-"),
            (None, "---------"),
            (None, "!@#$%^&*()"),
        ],
    )
    def test_machinify(self, expected: str | None, source: str) -> None:
        sut = MachineName.machinify(source)
        assert sut == expected
        if sut is not None:
            assert sut.persistent

    def test_is_frozen(self) -> None:
        assert MachineName().is_frozen


class TestInvalidMachineName:
    def test_new(self) -> None:
        value = "my-first-machine-name"
        assert value in str(InvalidMachineName(value))
