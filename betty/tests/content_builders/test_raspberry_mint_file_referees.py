__lazy_modules__ = {
    "betty.content_builders.raspberry_mint_file_referees",
    "betty.document",
    "betty.entities.file_reference",
    "betty.test_utils.associations.has_file_references",
    "betty.test_utils.conftest",
}

import pytest

from betty.content_builders.raspberry_mint_file_referees import FileReferees
from betty.document import Document
from betty.entities.file import File
from betty.entities.file_reference import FileReference
from betty.entities.person import Person
from betty.entities.place import Place
from betty.test_utils.associations.has_file_references import DummyHasFileReferences
from betty.test_utils.conftest import NewIsolatedProject


class TestFileReferees:
    @pytest.mark.parametrize(
        "resource",
        [
            None,
            object(),
            Person(),
            Place(),
            File(__file__),
        ],
    )
    async def test_build_template__without_referees(
        self, resource: object, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with (
            new_isolated_project(support=[FileReferees]) as project,
            project,
        ):
            sut = await FileReferees.new(project)
        assert await sut.build(document=Document(resource)) is None

    async def test_build_template__with_referee(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        referee = DummyHasFileReferences()
        resource = File(__file__)
        FileReference(referee, resource)
        async with (
            new_isolated_project(support=[FileReferees]) as project,
            project,
        ):
            sut = await FileReferees.new(project)
            actual = await sut.build(document=Document(resource))
        assert actual is not None
        assert referee.id in actual
