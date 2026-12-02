__lazy_modules__ = {
    "betty.content_builders.raspberry_mint_media_gallery",
    "betty.document",
    "betty.entities.file",
    "betty.entities.file_reference",
    "betty.entities.person",
    "betty.localizer",
    "betty.test_utils.conftest",
}

from betty.content_builders.raspberry_mint_media_gallery import MediaGallery
from betty.document import Document
from betty.entities.file import File
from betty.entities.file_reference import FileReference
from betty.entities.person import Person
from betty.localizer import default_localizer
from betty.test_utils.conftest import NewIsolatedProject


class TestMediaGallery:
    async def test_build_template__without_has_file_references(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with (
            new_isolated_project(support=[MediaGallery]) as project,
            project,
        ):
            sut = await MediaGallery.new(project)
            assert await sut.build(document=Document(object())) is None

    async def test_build_template__with_has_file_references_without_file_references(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        resource = Person()
        async with (
            new_isolated_project(support=[MediaGallery]) as project,
            project,
        ):
            sut = await MediaGallery.new(project)
            assert await sut.build(document=Document(resource)) is None

    async def test_build_template__with_has_file_references_with_file_references(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        resource = Person()
        file = File(__file__)
        FileReference(resource, file)
        async with (
            new_isolated_project(support=[MediaGallery]) as project,
            project,
        ):
            sut = await MediaGallery.new(project)
            actual = await sut.build(document=Document(resource))
        assert actual is not None
        assert default_localizer.localize(file.label) in actual
