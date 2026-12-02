from __future__ import annotations

__lazy_modules__ = {
    "betty.data",
    "betty.datas.aggregate.record",
    "betty.freezers.init",
    "betty.test_utils.entity",
    "betty.typing",
    "pytest",
    "unittest.mock",
}

from typing import TYPE_CHECKING, Any, TypeGuard
from unittest.mock import MagicMock

import pytest

from betty.association import (
    AssociateResolver,
    Association,
    BiResolver,
    HasAssociations,
    UnresolvedAssociate,
    resolve_associate,
    resolve_associates,
)
from betty.data import DataDefinition
from betty.datas.aggregate.record import FieldDefinition
from betty.entity import Entity, EntityDefinition
from betty.freezers.attr import AttrFreezable
from betty.freezers.init import FrozenOnInit
from betty.test_utils.entity import DummyEntityOne
from betty.test_utils.locale.localizable import dummy_countable_localizable
from betty.typing import Unreachable

if TYPE_CHECKING:
    from collections.abc import Iterable

    from pytest_mock import MockerFixture


class _Association[AssociateT: Entity = Entity](
    Association[AssociateT, AssociateT, AssociateT]
):
    def __init__(
        self,
        associate: type[AssociateT] | str,
        associate_attr: Association | str | None = None,
        /,
    ):
        super().__init__(
            FieldDefinition(DataDefinition(label="-")),
            associate,
            associate_attr,
        )

    def is_resolver(self, value: Any, /) -> TypeGuard[AssociateResolver[AssociateT]]:
        raise Unreachable

    def resolve(self, owner: HasAssociations, /) -> None:
        raise Unreachable

    def associate(self, owner: HasAssociations, associate: AssociateT, /) -> None:
        raise Unreachable

    def disassociate(self, owner: HasAssociations, associate: AssociateT, /) -> None:
        raise Unreachable

    def get_associates(self, owner: HasAssociations, /) -> Iterable[AssociateT]:
        raise Unreachable

    def get(self, owner: HasAssociations, /) -> AssociateT:
        raise Unreachable

    def freeze(self, owner: HasAssociations, /) -> None:
        pass


@EntityDefinition(
    "named",
    label="-",
    label_plural="-",
    label_countable=dummy_countable_localizable,
)
class _NamedEntity(AttrFreezable, Entity):
    association = _Association["_TypedEntity"](
        "betty.tests.test_association:_TypedEntity"
    )


@EntityDefinition(
    "typed",
    label="-",
    label_plural="-",
    label_countable=dummy_countable_localizable,
)
class _TypedEntity(AttrFreezable, Entity):
    association = _Association[_NamedEntity](_NamedEntity)


@EntityDefinition(
    "bi-named",
    label="-",
    label_plural="-",
    label_countable=dummy_countable_localizable,
)
class _BiNamedEntity(AttrFreezable, Entity):
    association = _Association["_BiTypedEntity"](
        "betty.tests.test_association:_BiTypedEntity", "association"
    )


@EntityDefinition(
    "bi-typed",
    label="-",
    label_plural="-",
    label_countable=dummy_countable_localizable,
)
class _BiTypedEntity(AttrFreezable, Entity):
    association = _Association(_BiNamedEntity, _BiNamedEntity.association)


class _AssociateDeclaresBidirectionalityOwner(AttrFreezable, Entity):
    association = _Association["_AssociateDeclaresBidirectionalityAssociate"](
        "betty.tests.test_association:_AssociateDeclaresBidirectionalityAssociate"
    )


class _AssociateDeclaresBidirectionalityAssociate(AttrFreezable, Entity):
    association = _Association(
        _AssociateDeclaresBidirectionalityOwner,
        _AssociateDeclaresBidirectionalityOwner.association,
    )


class TestAssociation:
    def test_associate_attr__without(self) -> None:
        assert _NamedEntity.association.associate_attr is None
        assert _TypedEntity.association.associate_attr is None

    def test_associate_attr__with_attr(self) -> None:
        assert _BiTypedEntity.association.associate_attr is _BiNamedEntity.association

    def test_associate_attr__with_name(self) -> None:
        assert _BiNamedEntity.association.associate_attr is _BiTypedEntity.association

    def test_associate_attr__associate_type_declares_bidirectionality(self) -> None:
        assert (
            _AssociateDeclaresBidirectionalityOwner.association.associate_attr
            is _AssociateDeclaresBidirectionalityAssociate.association
        )

    def test_associate_attr_name__with_attr(self) -> None:
        assert _BiTypedEntity.association.associate_attr_name == "association"

    def test_associate_attr_name__with_name(self) -> None:
        assert _BiNamedEntity.association.associate_attr_name == "association"

    def test_associate_type__with_type(self) -> None:
        assert _TypedEntity.association.associate_type is _NamedEntity
        assert _BiTypedEntity.association.associate_type is _BiNamedEntity

    def test_associate_type__with_name(self) -> None:
        assert _NamedEntity.association.associate_type is _TypedEntity
        assert _BiNamedEntity.association.associate_type is _BiTypedEntity

    def test_assert_not_resolver__without_resolver(self) -> None:
        class IsNoResolverAssociation(_Association):
            def is_resolver(self, value: Any, /) -> TypeGuard[AssociateResolver]:
                return False

        @EntityDefinition(
            "named",
            label="-",
            label_plural="-",
            label_countable=dummy_countable_localizable,
        )
        class _Entity(AttrFreezable, Entity):
            association = IsNoResolverAssociation(_TypedEntity)

        _Entity.association.assert_not_resolver(_Entity(), _TypedEntity())

    def test_assert_not_resolver__with_resolver(self) -> None:
        class IsResolverAssociation(_Association):
            def is_resolver(self, value: Any, /) -> TypeGuard[AssociateResolver]:
                return True

        @EntityDefinition(
            "named",
            label="-",
            label_plural="-",
            label_countable=dummy_countable_localizable,
        )
        class _Entity(AttrFreezable, Entity):
            association = IsResolverAssociation(_TypedEntity)

        with pytest.raises(UnresolvedAssociate):
            _Entity.association.assert_not_resolver(_Entity(), _TypedEntity())

    def test_is_settable(self) -> None:
        assert _Association(_TypedEntity).is_settable(_TypedEntity())


def test_resolve_associate__without_arguments() -> None:
    associate = DummyEntityOne()
    assert (
        resolve_associate(
            DummyEntityOne(), MagicMock(spec=Association), lambda: associate
        )
        is associate
    )


def test_resolve_associate__with_project() -> None:
    associate = DummyEntityOne()

    def resolver() -> Entity:
        return associate

    assert (
        resolve_associate(DummyEntityOne(), MagicMock(spec=Association), resolver)
        is associate
    )


def test_resolve_associate__with_owner_and_association() -> None:
    class _Owner(FrozenOnInit, HasAssociations):
        pass

    owner = _Owner()
    association = MagicMock(spec=Association)
    associate = DummyEntityOne()

    def resolver(
        resolver_owner: HasAssociations, resolver_association: Association
    ) -> Entity:
        assert resolver_owner is owner
        assert resolver_association is association
        return associate

    assert resolve_associate(owner, association, resolver) is associate


def test_resolve_associate__with_project_and_owner_and_association() -> None:
    class _Owner(FrozenOnInit, HasAssociations):
        pass

    owner = _Owner()
    association = MagicMock(spec=Association)
    associate = DummyEntityOne()

    def resolver(
        resolver_owner: HasAssociations, resolver_association: Association
    ) -> Entity:
        assert resolver_owner is owner
        assert resolver_association is association
        return associate

    assert resolve_associate(owner, association, resolver) is associate


def test_resolve_associates(mocker: MockerFixture) -> None:
    associate = DummyEntityOne()

    @EntityDefinition(
        "-",
        label="-",
        label_plural="-",
        label_countable=dummy_countable_localizable,
    )
    class _Entity(AttrFreezable, Entity):
        association = mocker.MagicMock(spec=Association)
        association.field = FieldDefinition(DataDefinition(label="-"))
        association.resolve.return_value = associate

    entity = _Entity()
    resolve_associates(entity)
    _Entity.association.resolve.assert_called_once_with(entity)


class TestUnresolvedAssociate:
    def test(self) -> None:
        assert str(
            UnresolvedAssociate(_NamedEntity(), _NamedEntity.association, _TypedEntity)
        )


class TestBiResolver:
    def test___call__(self, mocker: MockerFixture) -> None:
        owner = _BiNamedEntity()
        associate = _BiTypedEntity()
        sut = BiResolver[_BiTypedEntity](lambda: associate)
        m_associate = mocker.patch.object(_BiTypedEntity.association, "associate")
        assert sut(owner, _BiNamedEntity.association) is associate
        m_associate.assert_called_once_with(associate, owner)


class TestHasAssociations:
    def test___init__(self) -> None:
        class _Owner(FrozenOnInit, HasAssociations):
            my_first_association = _Association(DummyEntityOne)

        owner = _Owner()
        assert list(owner.associations) == [_Owner.my_first_association]
