__lazy_modules__ = {"inspect"}

from abc import ABCMeta, abstractmethod
from inspect import getmembers
from typing import final, override

from betty.classtools.mixin import Mixin


@final
class Minimal:
    pass


@final
@Mixin
class MinimalMixin:
    pass


@final
@MinimalMixin
class MinimalMix:
    pass


class MethodBase:
    def method(self) -> None:
        raise NotImplementedError


@final
@Mixin
class MethodMixin(MethodBase):
    @override
    def method(self) -> None:
        pass


@final
@MethodMixin
class MethodMix(MethodBase):
    pass


class AbstractMethodBase(metaclass=ABCMeta):
    @abstractmethod
    def method(self) -> None:
        pass


@final
@Mixin
class AbstractMethodMixin(AbstractMethodBase):
    @override
    def method(self) -> None:
        pass


# @todo How to be able to mark classes final?
# @final
@AbstractMethodMixin
class AbstractMethodMix(AbstractMethodBase):
    pass


class TestMixin:
    def test___call____minimal(self) -> None:
        assert list(dict(getmembers(MinimalMix)).keys()) == list(
            dict(getmembers(Minimal)).keys()
        )

    def test___call____method(self) -> None:
        assert MethodMix.method is MethodMixin.mixin.method
        assert MethodMix().method() is None

    def test___call____abstract_method(self) -> None:
        assert AbstractMethodMix.method is AbstractMethodMixin.mixin.method
        assert AbstractMethodMix().method() is None

    def test___call____super(self) -> None:
        # @todo Assert that a mixin method calling super() results in the concrete class's super method being called.
        raise NotImplementedError

    def test___call____property(self) -> None:
        # @todo Assert that a mixin @property method has its 3 constituent functions mixed in, including super() support.
        raise NotImplementedError

    def test___call____nested(self) -> None:
        # @todo Assert that a mix decorated with @MixinBar, which itself is decorated with @MixinFoo, receives all
        # @todo members of both mixins.
        raise NotImplementedError

    def test___call____bases(self) -> None:
        # @todo Assert that base classes are enforced.
        raise NotImplementedError
