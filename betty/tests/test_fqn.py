__lazy_modules__ = {"betty", "betty.typing", "typing"}

from typing import Any

import pytest

import betty
from betty import tests
from betty.fqn import Fqn, InvalidFqn
from betty.typing import Unreachable


class TestInvalidFqn:
    def test(self) -> None:
        assert (
            str(InvalidFqn("Hello, world!"))
            == '"Hello, world!" is not a valid fully-qualified-name.'
        )


class Target:
    class Target:
        pass

    def target(self) -> None:
        raise Unreachable


fqns = [
    ("betty.fqn:Fqn", Fqn(object)),
    ("builtins:object", object),
    ("builtins:object", object()),
    ("betty.tests.test_fqn:Target", Target),
    ("betty.tests.test_fqn:Target.Target", Target.Target),
    ("betty.tests.test_fqn:Target.target", Target.target),
]
fqn_strs = list(dict(fqns).keys())


class TestFqn:
    @pytest.mark.parametrize(
        ("expected", "value"),
        fqns,
    )
    def test___init__(self, expected: str, value: Any) -> None:
        fqn = Fqn(value)
        assert fqn == expected
        assert Fqn.parse(fqn) == expected

    def test___init____with_local_class(self) -> None:
        class Local:
            pass

        fqn = Fqn(Local)
        expected = "betty.tests.test_fqn:TestFqn.test___init____with_local_class.<locals>.Local"
        assert fqn == expected
        assert Fqn.parse(fqn) == expected

    def test___init____with_local_function(self) -> None:
        def local() -> None:
            raise Unreachable

        fqn = Fqn(local)
        expected = "betty.tests.test_fqn:TestFqn.test___init____with_local_function.<locals>.local"
        assert fqn == expected
        assert Fqn.parse(fqn) == expected

    @pytest.mark.parametrize(
        "value",
        fqn_strs,
    )
    def test_parse(self, value: str) -> None:
        assert Fqn.parse(value) == value

    def test_parse__with_invalid_str(self) -> None:
        with pytest.raises(InvalidFqn):
            Fqn.parse("Hello, world!")

    def test_parent(self) -> None:
        assert Fqn(betty).parent is None
        assert Fqn(tests).parent == "betty"
        assert Fqn(TestFqn).parent == "betty.tests.test_fqn"
        assert Fqn(TestFqn.test_parent).parent == "betty.tests.test_fqn.TestFqn"

    def test_module(self) -> None:
        assert Fqn(betty).module == "betty"
        assert Fqn(TestFqn).module == "betty.tests.test_fqn"
        assert Fqn(TestFqn.test_module).module == "betty.tests.test_fqn"

    def test_name(self) -> None:
        assert Fqn(betty).name == "betty"
        assert Fqn(TestFqn).name == "TestFqn"
        assert Fqn(TestFqn.test_name).name == "test_name"

    def test_relative_to(self) -> None:
        assert Fqn(tests).relative_to(tests)
        assert Fqn(tests).relative_to(betty)
        assert not Fqn(betty).relative_to(tests)
        assert Fqn(TestFqn).relative_to(TestFqn)
        assert Fqn(TestFqn).relative_to(tests)
        assert Fqn(TestFqn.test_relative_to).relative_to(tests)
        assert Fqn(TestFqn.test_relative_to).relative_to(TestFqn)

    def test___truediv__(self) -> None:
        assert Fqn(betty) / "tests" == "betty.tests"
