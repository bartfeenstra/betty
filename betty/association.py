"""
Entity associations.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.classtools.class_var",
    "betty.data",
    "betty.importlib",
    "inspect",
    "pkgutil",
}

from abc import abstractmethod
from inspect import signature
from pkgutil import resolve_name
from typing import (
    TYPE_CHECKING,
    Any,
    Final,
    Never,
    TypeGuard,
    final,
    overload,
    override,
)

from typing_extensions import sentinel

from betty.attr import Attr
from betty.classtools.class_var import ClassVars
from betty.data import DataDefinition, ResolvableDataDefinition
from betty.datas.aggregate.record.object import Object, ObjectDefinition
from betty.importlib import fully_qualified_name

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from ty_extensions import Intersection, Not

    from betty.datas.aggregate.record import FieldDefinition
    from betty.entity import Entity, EntityResolver


class HasAssociations[DefinitionT: ObjectDefinition](Object[DefinitionT]):
    """
    An object that has entity associations.
    """

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        cls.associations = ClassVars(cls, Association)


_AssociateAttrNotYetInitialized = sentinel("_AssociateAttrNotYetInitialized")


class Association[
    AssociateT: Entity = Entity,
    GetT = Any,
    SetT = Any,
    DefinitionT: DataDefinition = DataDefinition,
](Attr[HasAssociations, GetT, SetT, DefinitionT]):
    """
    An entity association.
    """

    def __init__(
        self,
        field: FieldDefinition[HasAssociations, GetT, DefinitionT]
        | ResolvableDataDefinition[DefinitionT],
        associate: type[AssociateT] | str,
        associate_attr: Association | str | None = None,
        /,
        *args: Any,
        **kwargs: Any,
    ):
        super().__init__(field, *args, **kwargs)
        self.associate_name: Final[str] = (
            fully_qualified_name(associate)
            if isinstance(associate, type)
            else associate
        )
        self.__associate: type[AssociateT] | None = (
            associate if isinstance(associate, type) else None
        )
        self.associate_attr_name: Final[str | None] = (
            associate_attr
            if isinstance(associate_attr, str) or associate_attr is None
            else associate_attr.ownership.name
        )
        self.__associate_attr: Association | None | _AssociateAttrNotYetInitialized = (
            associate_attr
            if isinstance(associate_attr, Association)
            else _AssociateAttrNotYetInitialized
        )

    @final
    @override
    def is_settable(self, owner: HasAssociations, /) -> bool:
        return True

    @final
    @property
    def associate_attr(self) -> Association | None:
        """
        Get the inverse association, if this association is bidirectional.
        """
        if self.__associate_attr is _AssociateAttrNotYetInitialized:
            if self.associate_attr_name is None:
                self.__associate_attr = self._bi_associate_attr()
            else:
                self.__associate_attr = getattr(
                    self.associate_type, self.associate_attr_name
                )
        return self.__associate_attr

    @final
    def _bi_associate_attr(self) -> Association | None:
        for associate_association in self.associate_type.associations:
            if (
                associate_association.associate_type is self.ownership.owner
                and associate_association.associate_attr_name == self.ownership.name
            ):
                return associate_association
        return None

    @final
    @property
    def associate_type(self) -> type[AssociateT]:
        """
        The type of any associate entities.

        This may be an abstract class.
        """
        if self.__associate is None:
            self.__associate = resolve_name(self.associate_name)
        return self.__associate

    @overload
    def assert_not_resolver[T](
        self, owner: HasAssociations, value: T, /
    ) -> Intersection[T, Not[AssociateResolver]]:
        pass

    @overload
    def assert_not_resolver(self, owner: HasAssociations, value: Any, /) -> Never:
        pass

    @final
    def assert_not_resolver(self, owner, value, /) -> bool:
        """
        Assert that a value is not an entity (associate) resolver.

        :raises UnresolvedAssociate:
        """
        if self.is_resolver(value):
            raise UnresolvedAssociate(owner, self, value)
        return value

    @abstractmethod
    def is_resolver(
        self, value: Associate[AssociateT], /
    ) -> TypeGuard[AssociateResolver[AssociateT]]:
        """
        Test that the value is an entity (associate) resolver.
        """

    @abstractmethod
    def resolve(self, owner: HasAssociations, /) -> None:
        """
        Resolve any associates the owner may have for this association.
        """

    @abstractmethod
    def associate(self, owner: HasAssociations, associate: AssociateT, /) -> None:
        """
        Associate two entities.
        """

    @abstractmethod
    def disassociate(self, owner: HasAssociations, associate: AssociateT, /) -> None:
        """
        Disassociate two entities.
        """

    @abstractmethod
    def get_associates(self, owner: HasAssociations, /) -> Iterable[AssociateT]:
        """
        Get the associates for the given owner.
        """


type AssociateResolver[AssociateT: Entity = Entity] = (
    EntityResolver[AssociateT]
    | Callable[[HasAssociations, Association[AssociateT]], AssociateT]
)
type Associate[AssociateT: Entity = Entity] = AssociateT | AssociateResolver[AssociateT]


@final
class UnresolvedAssociate(ValueError):
    """
    Raised when an entity (associate) resolver is encountered unexpectedly.
    """

    def __init__[AssociateT: Entity](
        self,
        owner: HasAssociations,
        association: Association[AssociateT],
        resolver: AssociateResolver[AssociateT],
        /,
    ):
        super().__init__(
            f"{owner!r} unexpectedly contains an unresolved associate entity ({resolver!r}) in {association.ownership.fully_qualified_name}. You MUST call {fully_qualified_name(resolve_associates)}() on your objects after setting your resolvers on their associations."
        )


def resolve_associate[AssociateT: Entity](
    owner: HasAssociations,
    association: Association[AssociateT],
    resolver: AssociateResolver[AssociateT],
    /,
) -> AssociateT:
    """
    Resolve an associate resolver.
    """
    from betty.entity import resolve

    if len(signature(resolver).parameters) == 2:
        return resolver(
            owner,  # ty: ignore[too-many-positional-arguments]
            association,
        )
    return resolve(  # ty:ignore[invalid-return-type]
        resolver,  # ty: ignore[invalid-argument-type]
    )


def resolve_associates(*owners: HasAssociations) -> None:
    """
    Resolve all owners' associates.
    """
    for owner in owners:
        for association in owner.associations:
            association.resolve(owner)
    for owner in owners:
        for association in owner.associations:
            if associate_attr := association.associate_attr:
                for associate in association.get_associates(owner):
                    assert owner in associate_attr.get_associates(associate), (
                        f"Corrupt bidirectional association. Found {associate!r} in {association.ownership.fully_qualified_name} on {owner!r}, but did not find {owner!r} in {associate_attr.ownership.fully_qualified_name} on {associate!r}."
                    )


@final
class BiResolver[AssociateT: Entity]:
    """
    Wrap another entity (associate) resolver to bidirectionally associate the owner with the resolved associate.
    """

    def __init__(self, resolver: AssociateResolver[AssociateT], /):
        self._resolver = resolver

    def __call__(self, owner: Entity, association: Association[AssociateT], /):
        """
        Resolve the associate.
        """
        associate = resolve_associate(owner, association, self._resolver)
        assert (associate_attr := association.associate_attr)
        associate_attr.associate(associate, owner)
        return associate
