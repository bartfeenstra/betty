__lazy_modules__ = {
    "betty.content_builders.raspberry_mint_media",
    "betty.dirs",
    "betty.document",
    "betty.entities.file",
    "betty.localizer",
    "betty.media_type",
    "betty.test_utils.conftest",
}

from betty.content_builders.raspberry_mint_media import Media
from betty.dirs import builtin_asset_directory
from betty.document import Document
from betty.entities.file import File
from betty.localizer import default_localizer
from betty.media_type import MediaType
from betty.test_utils.conftest import NewIsolatedProject


class TestMedia:
    async def test_build_template__without_file(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with (
            new_isolated_project(support=[Media]) as project,
            project,
        ):
            sut = await Media.new(project)
            assert await sut.build(document=Document(object())) is None

    async def test_build_template__with_file(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        resource = File(
            builtin_asset_directory / "public" / "static" / "betty-16x16.png",
            media_type=MediaType("image/png"),
        )
        async with (
            new_isolated_project(support=[Media]) as project,
            project,
        ):
            sut = await Media.new(project)
            actual = await sut.build(document=Document(resource))
        assert actual is not None
        assert default_localizer.localize(resource.label) in actual
