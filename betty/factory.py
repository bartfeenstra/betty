"""
Object factories.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.asyncio",
    "betty.data",
    "betty.importlib",
    "betty.service",
    "collections.abc",
    "inspect",
}

import inspect
from abc import ABCMeta, abstractmethod
from collections.abc import Callable, Coroutine
from inspect import Parameter
from typing import TYPE_CHECKING, Any, Self, final

from betty.asyncio import resolve_await
from betty.data import Data
from betty.importlib import fully_qualified_name
from betty.service import ServiceLevel

if TYPE_CHECKING:
    from ty_extensions import Intersection


class FactoryError(RuntimeError):
    """
    Raised when a factory could not create an object.
    """


class UnsupportedManufacturer(FactoryError):
    """
    Raised when a manufacturer cannot be used to create a new object.
    """


class ManufacturerError(FactoryError):
    """
    Raised when a manufacturer raised an error while creating a new object.
    """


class Manufacturable(metaclass=ABCMeta):
    """
    Allow this type to be instantiated using a :py:class:`betty.service.ServiceLevel`.
    """

    @classmethod
    @abstractmethod
    async def new(cls, services: ServiceLevel, /) -> Self:
        """
        Create a new instance using the given service level.
        """


type Manufacturer[T] = (
    type[Intersection[T, Manufacturable]]
    | Callable[[], Coroutine[Any, Any, T] | T]
    | Callable[[ServiceLevel], Coroutine[Any, Any, T] | T]
)


class DataManufacturable[DataT: Data](metaclass=ABCMeta):
    """
    A class that can be initialized using defined data.
    """

    @classmethod
    @abstractmethod
    async def new(cls, services: ServiceLevel, data: DataT, /) -> Self:
        """
        Create a new instance using the given service level and defined data.
        """

    @classmethod
    @abstractmethod
    def new_data_cls(cls) -> type[DataT]:
        """
        The object's defined data class.
        """


@final
class Factory:
    """
    The object factory.
    """

    def __init__(self, services: ServiceLevel, /):
        self._services = services

    async def new[T](self, manufacturer: Manufacturer[T], /) -> T:
        """
        Create a new instance.

        :raises FactoryError: raised when ``manufacturer`` could not be called.
        """
        if isinstance(manufacturer, type) and issubclass(manufacturer, Manufacturable):
            return await manufacturer.new(self._services)  # ty:ignore[invalid-return-type, invalid-argument-type]
        args = self._args(manufacturer)
        if args is None:
            raise UnsupportedManufacturer(
                f'{manufacturer!r} must not have any required arguments, except optionally a first argument typed on {fully_qualified_name(ServiceLevel)} and/or named "services".'
            )
        try:
            return await resolve_await(manufacturer(*args))
        except Exception as error:
            raise ManufacturerError(
                f"{manufacturer!r} raised an unexpected error when creating a new object."
            ) from error

    def _args(self, manufacturer: Manufacturer) -> tuple | None:
        parameters = tuple(inspect.signature(manufacturer).parameters.values())
        if not parameters:
            return ()
        if (
            parameters[0].annotation is ServiceLevel or parameters[0].name == "services"
        ) and self._optional(*parameters[1:]):
            return (self._services,)
        if self._optional(*parameters):
            return ()
        return None

    def _optional(self, *parameters: Parameter) -> bool:
        return all(
            parameter.default is not Parameter.empty
            or parameter.kind in (Parameter.VAR_POSITIONAL, Parameter.VAR_KEYWORD)
            for parameter in parameters
        )
