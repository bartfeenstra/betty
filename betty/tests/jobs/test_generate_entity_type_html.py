__lazy_modules__ = {
    "betty.entity",
    "betty.jobs.generate_entity_type",
    "betty.jobs.generate_entity_type_html",
    "betty.jobs.generate_www_directory",
    "betty.test_utils.conftest",
    "betty.test_utils.jinja",
    "betty.test_utils.job",
}

import pytest

from betty.entities.event import Event
from betty.entities.person import Person
from betty.entities.place import Place
from betty.entities.source import Source
from betty.entity import Entity
from betty.jobs.generate_entity_type import GenerateEntityType
from betty.jobs.generate_entity_type_html import GenerateEntityTypeHtml
from betty.jobs.generate_www_directory import GenerateWwwDirectory
from betty.test_utils.conftest import NewIsolatedProject
from betty.test_utils.jinja import assert_betty_html
from betty.test_utils.job import do


class TestGenerateEntityTypeHtml:
    @pytest.mark.parametrize(
        "entity_type",
        [
            Event,
            Person,
            Place,
            Source,
        ],
    )
    async def test_do(
        self,
        entity_type: type[Entity],
        new_isolated_project: NewIsolatedProject,
    ) -> None:
        async with new_isolated_project() as project:
            project.generate_entity_list_html = [entity_type]
            async with project:
                await do(
                    GenerateWwwDirectory(project=project),
                    GenerateEntityType(entity_type, project=project),
                    GenerateEntityTypeHtml(entity_type, project=project),
                )

                await assert_betty_html(
                    project, f"/{entity_type.definition.id}/index.html"
                )

    async def test_do__with_pager(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with new_isolated_project() as project:
            project.generate_entity_list_html = [Place]
            project.per_page = 1
            async with project:
                place_one = Place(id="my-first-place")
                place_two = Place(id="my-second-place")
                project.ancestry.add(place_one, place_two)
                await do(
                    GenerateWwwDirectory(project=project),
                    GenerateEntityType(Place, project=project),
                    GenerateEntityTypeHtml(Place, project=project),
                )

                await assert_betty_html(project, "/place/page--2/index.html")
