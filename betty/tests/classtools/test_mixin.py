__lazy_modules__ = {
    "betty.classtools.base",
    "betty.classtools.mixin",
    "collections.abc",
    "inspect",
    "typing",
}

from abc import ABCMeta, abstractmethod
from collections.abc import Iterable
from inspect import getmembers
from typing import Any, final, override

import pytest
from typing_extensions import sentinel

from betty.classtools.base import MissingBase
from betty.classtools.mixin import mix, mixin


def test_mixin__minimal() -> None:
    @final
    class Minimal:
        pass

    @final
    @mixin
    class MinimalMixin:
        pass

    @final
    @MinimalMixin
    class MinimalTarget:
        pass

    assert list(dict(getmembers(MinimalTarget)).keys()) == list(
        dict(getmembers(Minimal)).keys()
    )


def test_mixin__override() -> None:
    @final
    @mixin
    class OverriddenMixin:
        overridden = False

    @final
    @OverriddenMixin
    class OverriddenTarget:
        overridden = True

    assert OverriddenTarget().overridden is True


def test_mixin__chained() -> None:
    @final
    @mixin
    class UpstreamMixin:
        upstream = "W(h)ee!"

    @final
    @mixin
    @UpstreamMixin
    class DownstreamMixin:
        downstream = "If it rains, it pours..."

    @final
    @DownstreamMixin
    class ChainedTarget:
        pass

    target = ChainedTarget()
    assert target.upstream == "W(h)ee!"  # ty:ignore[unresolved-attribute]
    assert target.downstream == "If it rains, it pours..."  # ty:ignore[unresolved-attribute]


def test_mixin__mixin_base() -> None:
    class _Base:
        pass

    with pytest.raises(MissingBase):

        @final
        @mixin.base(_Base)  # ty: ignore[invalid-argument-type]
        class UnbasedMixin:
            pass


def test_mixin__target_base() -> None:
    class _Base:
        pass

    @final
    @mixin.base(_Base)
    class BasedMixin(_Base):
        pass

    with pytest.raises(MissingBase):

        @final
        @BasedMixin  # ty: ignore[invalid-argument-type]
        class UnbasedTarget:
            pass


def test_mix__with_unsupported_type() -> None:
    class UnsupportedType:
        pass

    class Target:
        pass

    with pytest.raises(TypeError):
        mix(UnsupportedType(), Target)


def test_mix_function__super_call() -> None:
    @final
    @mixin
    class SuperCallMixin:
        @final
        def method(self) -> str:
            return super().method().upper()  # ty: ignore[unresolved-attribute]

    class Super:
        def method(self) -> str:
            return "Hello, world!"

    @final
    @SuperCallMixin
    class SuperCallTarget(Super):
        pass

    assert SuperCallTarget().method() == "HELLO, WORLD!"


def test_mix_method__with_classmethod() -> None:
    @final
    @mixin
    class ClassmethodMixin:
        @classmethod
        def classmethod(cls) -> str:
            assert cls is ClassmethodTarget
            return "Hello, world!"

    @final
    @ClassmethodMixin
    class ClassmethodTarget:
        pass

    assert ClassmethodTarget().classmethod() == "Hello, world!"  # ty:ignore[unresolved-attribute]


def test_mix_method__with_staticmethod() -> None:
    @final
    @mixin
    class StaticmethodMixin:
        @staticmethod
        def staticmethod() -> str:
            return "Hello, world!"

    @final
    @StaticmethodMixin
    class StaticmethodTarget:
        pass

    assert StaticmethodTarget().staticmethod() == "Hello, world!"  # ty:ignore[unresolved-attribute]


def test_mix_abstract_method() -> None:
    class AbstractMethodBase(metaclass=ABCMeta):
        @abstractmethod
        def method(self, arg: str, /) -> str:
            pass

    @final
    @mixin.base(AbstractMethodBase)
    class AbstractMethodMixin(AbstractMethodBase):
        @override
        def method(self, arg: str, /) -> str:
            return arg.upper()

    @final
    @AbstractMethodMixin
    class AbstractMethodTarget(AbstractMethodBase):  # ty: ignore[abstract-method-in-final-class]
        pass

    assert AbstractMethodTarget().method("Hello!") == "HELLO!"  # ty: ignore[call-non-callable]


def test_mix_property__minimal() -> None:
    @final
    @mixin
    class PropertyMixin:
        property = property()

    @final
    @PropertyMixin
    class PropertyTarget:
        pass

    with pytest.raises(AttributeError):
        assert PropertyTarget().property  # ty:ignore[unresolved-attribute]


def test_mix_property__full() -> None:
    @final
    @mixin
    class PropertyMixin:
        _property: str | None = None

        @property
        def property_(self) -> str | None:
            return self._property

        @property_.setter
        def property_(self, value: str) -> None:
            self._property = value

        @property_.deleter
        def property_(self) -> None:
            self._property = None

    @final
    @PropertyMixin
    class PropertyTarget:
        pass

    target = PropertyTarget()
    assert target.property_ is None  # ty:ignore[unresolved-attribute]
    target.property_ = "Hello, world!"  # ty:ignore[unresolved-attribute]
    assert target.property_ == "Hello, world!"  # ty:ignore[unresolved-attribute]
    del target.property_  # ty:ignore[unresolved-attribute]
    assert target.property_ is None  # ty:ignore[unresolved-attribute]


@pytest.mark.parametrize(
    "member",
    [
        True,
        False,
        1.23,
        123,
        None,
        sentinel("MyFirstSentinel"),
        "Hello, world!",
        object,
    ],
)
def test_mixed_pipe(member: Any) -> None:
    with mix(member, object)(object) as target:
        assert target == member


@pytest.mark.parametrize(
    "member",
    [
        ["Hello", "world"],
        {"Hello", "world"},
        ("Hello", "world"),
    ],
)
def test_mixed_iterable(member: Iterable) -> None:
    with mix(member, object)(object) as target:
        assert target == member
        assert target is not member
