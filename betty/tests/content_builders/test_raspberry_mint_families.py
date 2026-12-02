__lazy_modules__ = {
    "betty.content_builders.raspberry_mint_families",
    "betty.document",
    "betty.entities.person",
    "betty.test_utils.conftest",
}

import pytest

from betty.content_builders.raspberry_mint_families import Families
from betty.document import Document
from betty.entities.event import Event
from betty.entities.person import Person
from betty.entities.place import Place
from betty.test_utils.conftest import NewIsolatedProject


class TestFamilies:
    @pytest.mark.parametrize(
        "resource",
        [
            None,
            object(),
            Place(),
            Event(),
        ],
    )
    async def test_build_template__without_person(
        self, resource: object, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with (
            new_isolated_project(support=[Families]) as project,
            project,
        ):
            sut = await Families.new(project)
        assert await sut.build(document=Document(resource)) is None

    async def test_build_template__with_person(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        parent = Person(id="parent")
        resource = Person(id="resource", parents=[parent])
        child = Person(id="child", parents=[resource])
        async with (
            new_isolated_project(support=[Families]) as project,
            project,
        ):
            project.ancestry.add(resource)
            sut = await Families.new(project)
            actual = await sut.build(document=Document(resource))
        assert actual is not None
        assert parent.id in actual
        assert child.id in actual
