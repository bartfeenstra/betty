from __future__ import annotations

__lazy_modules__ = {
    "betty.content_builder",
    "betty.content_builders.static",
    "betty.entity",
    "betty.exception",
    "betty.project",
    "betty.project.generate",
    "betty.test_utils.entity",
    "pytest",
}

from typing import TYPE_CHECKING

import pytest

from betty.content_builder import ContentBuilderManufacturer
from betty.content_builders.static import Static
from betty.entity import EntityDefinition
from betty.exception import HumanFacingException
from betty.project import Project
from betty.project.generate import generate
from betty.service_providers.raspberry_mint import (
    RaspberryMint,
    RaspberryMintConfig,
    Region,
)
from betty.test_utils.data import DataTestBase
from betty.test_utils.entity import DummyEntityOne
from betty.tests.conftest import webpack_test

if TYPE_CHECKING:
    from betty.test_utils.conftest import NewIsolatedProject


class TestRaspberryMint:
    async def test_primary_color(self, isolated_project: Project) -> None:
        async with RaspberryMint(
            project=isolated_project, primary_color="#aabbcc"
        ) as sut:
            assert sut.primary_color == "#aabbcc"

    async def test_secondary_color(self, isolated_project: Project) -> None:
        async with RaspberryMint(
            project=isolated_project, secondary_color="#aabbcc"
        ) as sut:
            assert sut.secondary_color == "#aabbcc"

    async def test_tertiary_color(self, isolated_project: Project) -> None:
        async with RaspberryMint(
            project=isolated_project, tertiary_color="#aabbcc"
        ) as sut:
            assert sut.tertiary_color == "#aabbcc"

    async def test_regional_content__with_defaults(
        self, isolated_project: Project
    ) -> None:
        async with RaspberryMint(project=isolated_project) as sut:
            assert (await sut.regional_content)[Region.ENTITY_PAGE_CONTENT]

    async def test_regional_content__with_region_without_content(
        self, isolated_project: Project
    ) -> None:
        async with RaspberryMint(
            project=isolated_project, regional_content={Region.FRONT_PAGE_CONTENT: []}
        ) as sut:
            assert (await sut.regional_content)[Region.FRONT_PAGE_CONTENT] == []

    async def test_regional_content__with_region_with_content(
        self, isolated_project: Project
    ) -> None:
        async with RaspberryMint(
            project=isolated_project,
            regional_content={
                Region.FRONT_PAGE_CONTENT: [ContentBuilderManufacturer(Static)]
            },
        ) as sut:
            assert isinstance(
                (await sut.regional_content)[Region.FRONT_PAGE_CONTENT.value][0], Static
            )

    @webpack_test
    async def test_generate(self, new_isolated_project: NewIsolatedProject) -> None:
        async with new_isolated_project() as project:
            Project.service_providers.add_init_plugins(project, RaspberryMint)
            async with project:
                await generate(project)
                assert (project.www_directory / "betty.webmanifest").is_file()


class TestRegion:
    async def test_all(self, new_isolated_project: NewIsolatedProject) -> None:
        async with new_isolated_project(
            plugins={EntityDefinition: [DummyEntityOne]},
        ) as project:
            project.generate_entity_list_html = [DummyEntityOne]
            async with project:
                assert "entity-page-content--dummy-one" in await Region.all(project)

    def test_resolve__with_enum(self) -> None:
        assert Region.resolve(Region.FRONT_PAGE_CONTENT) == "front-page-content"

    def test_resolve__with_string(self) -> None:
        assert Region.resolve("my-first-region") == "my-first-region"


class TestRaspberryMintConfig(DataTestBase[RaspberryMintConfig]):
    sut_cls = RaspberryMintConfig

    async def test_validate__should_validate_featured_entities_configuration(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        sut = RaspberryMintConfig(regional_content={"unknown-region": []})
        async with new_isolated_project() as project:
            Project.service_providers.add_init_plugins(project, RaspberryMint)
            async with project:
                with pytest.raises(HumanFacingException) as exc_info:
                    await sut.validate(project)
        assert 'data.regional_content["unknown-region"]' in str(exc_info.value)

    def test_primary_color__from___init__(self) -> None:
        color = "#000000"
        sut = RaspberryMintConfig(primary_color=color)
        assert sut.primary_color == color

    def test_secondary_color__from___init__(self) -> None:
        color = "#000000"
        sut = RaspberryMintConfig(secondary_color=color)
        assert sut.secondary_color == color

    def test_tertiary_color__from___init__(self) -> None:
        color = "#000000"
        sut = RaspberryMintConfig(tertiary_color=color)
        assert sut.tertiary_color == color

    def test_regional_content__from___init__(self) -> None:
        content = ContentBuilderManufacturer("my-first-plugin")
        sut = RaspberryMintConfig(
            regional_content={
                Region.FRONT_PAGE_CONTENT: [content],
            }
        )
        assert sut.regional_content[Region.FRONT_PAGE_CONTENT][0] is content
