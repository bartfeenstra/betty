__lazy_modules__ = {
    "betty.content_builder",
    "betty.content_builders.render",
    "betty.content_builders.static",
    "betty.document",
    "betty.test_utils.conftest",
}

from betty.content_builder import ContentBuilderManufacturer
from betty.content_builders.raspberry_mint_section import Section, SectionConfig
from betty.content_builders.render import Render, RenderConfig
from betty.content_builders.static import Static
from betty.document import Document
from betty.test_utils.conftest import NewIsolatedProject
from betty.test_utils.data import DataTestBase


class TestSectionConfig(DataTestBase[SectionConfig]):
    sut_cls = SectionConfig

    def test_content(self) -> None:
        sut = SectionConfig(ContentBuilderManufacturer("my-first-content"), heading="-")
        assert sut.content[0].plugin_id == "my-first-content"

    def test_heading(self) -> None:
        heading = "My First Section"
        sut = SectionConfig(
            ContentBuilderManufacturer("my-first-content"), heading=heading
        )
        assert sut.heading == heading

    def test_name(self) -> None:
        sut = SectionConfig(
            ContentBuilderManufacturer("my-first-content"),
            name="my-first-section",
            heading="-",
        )
        assert sut.name == "my-first-section"

    def test_visually_hide_heading(self) -> None:
        sut = SectionConfig(
            ContentBuilderManufacturer("my-first-content"),
            heading="-",
            visually_hide_heading=True,
        )
        assert sut.visually_hide_heading


class TestSection:
    async def test_build_template__without_content(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with (
            new_isolated_project(support=[Section]) as project,
            project,
        ):
            sut = await Section.new(
                project,
                SectionConfig(
                    ContentBuilderManufacturer(Static),
                    heading="My First Section",
                ),
            )
            assert await sut.build(document=Document()) is None

    async def test_build_template__with_content(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with (
            new_isolated_project(support=[Section]) as project,
            project,
        ):
            sut = await Section.new(
                project,
                SectionConfig(
                    ContentBuilderManufacturer(
                        Render,
                        RenderConfig("My First Content"),
                    ),
                    heading="My First Section",
                ),
            )
            actual = await sut.build(document=Document())
        assert actual is not None
        assert "My First Section" in actual
        assert "My First Content" in actual

    async def test_build_template__with_name(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with (
            new_isolated_project(support=[Section]) as project,
            project,
        ):
            sut = await Section.new(
                project,
                SectionConfig(
                    ContentBuilderManufacturer(
                        Render,
                        RenderConfig("My First Content"),
                    ),
                    name="my-first-section",
                    heading="My First Section",
                ),
            )
            actual = await sut.build(document=Document())
        assert actual is not None
        assert "my-first-section" in actual

    async def test_build_template__with_visually_hide_heading(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with (
            new_isolated_project(support=[Section]) as project,
            project,
        ):
            sut = await Section.new(
                project,
                SectionConfig(
                    ContentBuilderManufacturer(
                        Render,
                        RenderConfig("My First Content"),
                    ),
                    visually_hide_heading=True,
                    heading="My First Section",
                ),
            )
            actual = await sut.build(document=Document())
        assert actual is not None
        assert "visually-hidden" in actual
