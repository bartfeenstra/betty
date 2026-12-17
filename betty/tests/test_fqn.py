__lazy_modules__ = {"betty.fqn", "betty.typing"}

from betty.fqn import fqn, relative_to
from betty.typing import Unreachable


class _FqnTestTarget:
    def fqn_test_target(self) -> None:
        raise Unreachable


def _fqn_test_target() -> None:
    raise Unreachable


def test_fqn() -> None:
    assert fqn(object) == "builtins:object"
    assert fqn(object()) == "builtins:object"
    assert fqn(_FqnTestTarget) == "betty.tests.test_fqn:_FqnTestTarget"
    assert fqn(_FqnTestTarget()) == "betty.tests.test_fqn:_FqnTestTarget"
    assert (
        fqn(_FqnTestTarget.fqn_test_target)
        == "betty.tests.test_fqn:_FqnTestTarget.fqn_test_target"
    )
    assert fqn(_fqn_test_target) == "betty.tests.test_fqn:_fqn_test_target"


def test_relative_to() -> None:
    assert relative_to("foo", "foo")
    assert not relative_to("foo", "bar")
    assert relative_to("foo.bar", "foo.bar")
    assert relative_to("foo:bar", "foo:bar")
    assert not relative_to("foo.bar", "foo:bar")
    assert relative_to("foo.bar", "foo.bar.baz")
    assert relative_to("foo.bar", "foo.bar:baz")
