"""
To-one entity associations.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.datas.aggregate.record",
    "betty.datas.entity_as_reference",
    "betty.entity",
    "contextlib",
}

from contextlib import suppress
from typing import TYPE_CHECKING, ClassVar, TypeGuard, cast, final, override

from betty.association import (
    Associate,
    AssociateResolver,
    Association,
    HasAssociations,
    resolve_associate,
)
from betty.classtools.store import StoreClassVar
from betty.datas.aggregate.record import FieldDefinition
from betty.datas.entity_as_reference import EntityAsReferenceDefinition
from betty.entity import Entity

if TYPE_CHECKING:
    from collections.abc import Iterable

    from betty.data import DataDefinition
    from betty.localizer import AnyLocalizable


@final
class MissingAssociate(AttributeError):
    """
    Raised when a to-one association is missing its required associate.
    """

    def __init__(
        self, association: Association, owner: HasAssociations, reason: str, /
    ):
        super().__init__(
            f"Missing associate for {association.ownership.fully_qualified_name} on {owner!r}. {reason}"
        )


class _MissingAssociate:
    message: ClassVar[str]

    def __new__(cls):  # noqa: D102
        raise TypeError(f"{cls.__name__} cannot be initialized.")


@final
class _NotInitialized(_MissingAssociate):
    message: ClassVar[str] = (
        "It was never initialized with a value. You **MUST** ensure a value is set by the time the owner is fully initialized."
    )


@final
class _Disassociated(_MissingAssociate):
    message: ClassVar[str] = (
        "The existing associate was removed from its inverse association."
    )


@final
class _OwnerDeleted(_MissingAssociate):
    message: ClassVar[str] = "The association was deleted from its owning entity."


@final
class Placeholder(_MissingAssociate):
    """
    A placeholder.
    """

    message = "A placeholder was set, but never explicitly replaced by a real associate entity."


type ToOneAssociate[AssociateT: Entity] = (
    Associate[AssociateT] | type[_MissingAssociate]
)


@final
class ToOne[AssociateT: Entity](
    StoreClassVar[HasAssociations, ToOneAssociate[AssociateT]],
    Association[AssociateT, AssociateT, ToOneAssociate[AssociateT]],
):
    r"""
    A \*-to-one entity association.
    """

    def __init__(
        self,
        associate: str | type[AssociateT],
        associate_attr: str | None = None,
        /,
        *,
        description: AnyLocalizable | None = None,
        label: AnyLocalizable,
    ):
        super().__init__(
            FieldDefinition(
                EntityAsReferenceDefinition(description=description, label=label)
            ),
            associate,
            associate_attr,
        )

    def _is_missing(
        self, value: ToOneAssociate[AssociateT]
    ) -> TypeGuard[_MissingAssociate]:
        return isinstance(value, type) and issubclass(value, _MissingAssociate)

    def _assert_not_missing(
        self, owner: HasAssociations, value: ToOneAssociate[AssociateT]
    ) -> None:
        if self._is_missing(value):
            raise MissingAssociate(
                self,  # ty:ignore[invalid-argument-type]
                owner,
                value.message,
            )

    @property
    def optional(
        self,
    ) -> Association[
        AssociateT,
        AssociateT | None,
        Associate[AssociateT] | None,
        DataDefinition[AssociateT | None],
    ]:
        """
        Return a new association like this one, but that also allows ``None``.
        """
        from betty.associations.optional_to_one import OptionalToOne

        return OptionalToOne(self)

    @override
    def is_resolver(
        self, value: ToOneAssociate[AssociateT], /
    ) -> TypeGuard[AssociateResolver[AssociateT]]:
        return not isinstance(value, self.associate_type) and not self._is_missing(
            value
        )

    @override
    def resolve(self, owner: HasAssociations, /) -> None:
        try:
            value = self._store.get(owner)
        except AttributeError:
            return
        if not isinstance(value, Entity):
            self._assert_not_missing(owner, value)
            self._store.set(
                owner,
                resolve_associate(owner, self, value),
            )

    @override
    def pre_init_owner(self, owner: HasAssociations, /) -> None:
        self._store.set(owner, _NotInitialized)

    @override
    def delete_owner(self, owner: HasAssociations, /) -> None:
        if associate_attr := self.associate_attr:
            existing_associate = self._store.get(owner)
            if isinstance(existing_associate, Entity) and isinstance(owner, Entity):
                associate_attr.disassociate(existing_associate, owner)
        self._store.set(owner, _OwnerDeleted)

    @override
    def set(self, owner: HasAssociations, value: ToOneAssociate[AssociateT], /) -> None:
        existing_associate: ToOneAssociate[AssociateT] | None = None
        with suppress(AttributeError):
            existing_associate = self._store.get(owner)
        if existing_associate is not None:
            self.assert_not_resolver(owner, existing_associate)
        if existing_associate == value:
            return
        self._store.set(owner, value)
        if (associate_attr := self.associate_attr) and isinstance(owner, Entity):
            if isinstance(existing_associate, Entity):
                associate_attr.disassociate(existing_associate, owner)
            if isinstance(value, Entity):
                associate_attr.associate(value, owner)

    @override
    def associate(self, owner: HasAssociations, associate: AssociateT, /) -> None:
        self._store.set(owner, associate)

    @override
    def disassociate(self, owner: HasAssociations, associate: AssociateT, /) -> None:
        self._store.set(owner, _Disassociated)

    @override
    def get(self, owner: HasAssociations, /) -> AssociateT:
        value = self._store.get(owner)
        self._assert_not_missing(owner, value)
        self.assert_not_resolver(owner, value)
        return cast(AssociateT, value)

    @override
    def get_associates(self, owner: HasAssociations, /) -> Iterable[AssociateT]:
        yield self.get(owner)
