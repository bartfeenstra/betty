__lazy_modules__ = {
    "betty.content_builders.wikipedia_summary",
    "betty.document",
    "betty.entities.link",
    "betty.test_utils.associations.has_links",
    "betty.test_utils.conftest",
    "betty.wiki.client",
    "pytest_mock",
}

from pytest_mock import MockerFixture

from betty.content_builders.wikipedia_summary import WikipediaSummary
from betty.document import Document
from betty.entities.link import Link
from betty.test_utils.associations.has_links import DummyHasLinks
from betty.test_utils.conftest import NewIsolatedProject
from betty.wiki.client import Summary


class TestWikipediaSummary:
    async def test_build_template__without_has_links_resource(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with (
            new_isolated_project(support=[WikipediaSummary]) as project,
            project,
        ):
            sut = await WikipediaSummary.new(project)
            assert await sut.build(document=Document()) is None

    async def test_build_template__with_has_links_resource(
        self, mocker: MockerFixture, new_isolated_project: NewIsolatedProject
    ) -> None:
        url = "https://en.wikipedia.org/wiki/Amsterdam"
        summary_content = "My first summary content"
        m_get_summary = mocker.patch("betty.wiki.client.Client.get_summary")
        m_get_summary.return_value = Summary(
            "en", "Amsterdam", "My First Summary", summary_content
        )
        resource = DummyHasLinks(links=[Link(url)])
        async with (
            new_isolated_project(support=[WikipediaSummary]) as project,
            project,
        ):
            project.ancestry.add(resource)
            sut = await WikipediaSummary.new(project)
            actual = await sut.build(document=Document(resource))
        assert actual is not None
        assert url in actual
        assert summary_content in actual
