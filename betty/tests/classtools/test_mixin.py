__lazy_modules__ = {"inspect"}

from abc import ABCMeta, abstractmethod
from inspect import getmembers
from typing import override

from betty.classtools.mixin import Mixin


class Minimal:
    pass


@Mixin
class MinimalMixin:
    pass


@MinimalMixin
class MinimalMix:
    pass


class MethodBase:
    def method(self) -> None:
        raise NotImplementedError


@Mixin
class MethodMixin(MethodBase):
    @override
    def method(self) -> None:
        pass


@MethodMixin
class MethodMix(MethodBase):
    pass


class AbstractMethodBase(metaclass=ABCMeta):
    @abstractmethod
    def method(self) -> None:
        pass


@Mixin
class AbstractMethodMixin(AbstractMethodBase):
    @override
    def method(self) -> None:
        pass


@AbstractMethodMixin
# @todo Not inheriting from the shared base should be an error...
# class AbstractMethodMix(AbstractMethodBase):
class AbstractMethodMix:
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
