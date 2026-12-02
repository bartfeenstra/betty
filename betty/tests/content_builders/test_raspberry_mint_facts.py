__lazy_modules__ = {
    "betty.content_builders.raspberry_mint_facts",
    "betty.document",
    "betty.entities.citation",
    "betty.entities.source",
    "betty.test_utils.associations.has_citations",
    "betty.test_utils.conftest",
}

import pytest

from betty.content_builders.raspberry_mint_facts import Facts
from betty.document import Document
from betty.entities.citation import Citation
from betty.entities.person import Person
from betty.entities.place import Place
from betty.entities.source import Source
from betty.test_utils.associations.has_citations import DummyHasCitations
from betty.test_utils.conftest import NewIsolatedProject


class TestFacts:
    @pytest.mark.parametrize(
        "resource",
        [
            None,
            object(),
            Person(),
            Place(),
        ],
    )
    async def test_build_template__without_associated_facts(
        self, resource: object, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with (
            new_isolated_project(support=[Facts]) as project,
            project,
        ):
            sut = await Facts.new(project)
        assert await sut.build(document=Document(resource)) is None

    async def test_build_template__with_citation(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        resource = Citation(source=Source())
        fact = DummyHasCitations(citations=[resource])
        async with (
            new_isolated_project(support=[Facts]) as project,
            project,
        ):
            sut = await Facts.new(project)
            actual = await sut.build(document=Document(resource))
        assert actual is not None
        assert fact.id in actual

    async def test_build_template__with_source(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        resource = Source()
        citation = Citation(source=resource)
        fact = DummyHasCitations(citations=[citation])
        async with (
            new_isolated_project(support=[Facts]) as project,
            project,
        ):
            sut = await Facts.new(project)
            actual = await sut.build(document=Document(resource))
        assert actual is not None
        assert fact.id in actual
