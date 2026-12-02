from __future__ import annotations

__lazy_modules__ = {
    "babel",
    "betty.copyright_notices.wikipedia_contributors",
    "betty.entities.link",
    "betty.entities.place",
    "betty.entities.source",
    "betty.entity.collection.pool",
    "betty.localizer",
    "betty.media_type",
    "betty.media_types",
    "betty.test_utils.entity",
    "betty.uis.no_op",
    "betty.wiki.client",
    "betty.wiki.populator",
    "geopy",
    "pathlib",
    "unittest.mock",
}

from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, call

from babel import Locale
from geopy import Point

from betty.copyright_notices.wikipedia_contributors import WikipediaContributors
from betty.entities.link import Link
from betty.entities.place import Place
from betty.entities.source import Source
from betty.entity.collection.pool import EntityPool
from betty.localizer import LocalizerRepository
from betty.media_type import MediaType
from betty.media_types import html
from betty.test_utils.entity import DummyEntityOne
from betty.uis.no_op import NoOpUi
from betty.wiki.client import Client, Image, Summary
from betty.wiki.populator import Populator

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class TestPopulator:
    async def test_populate__link_with_translations(
        self, mocker: MockerFixture, tmp_path: Path
    ) -> None:
        m_client = mocker.patch(
            "betty.wiki.client.Client", spec=Client, new_callable=AsyncMock
        )
        m_client.get_translations.return_value = {
            "nl": "Amsterdam",
            "uk": "Амстердам",
        }
        m_client.get_summary.side_effect = [
            Summary("en", "Amsterdam", "Amsterdam (en)", "Amsterdam (en)"),
            Summary("nl", "Amsterdam", "Amsterdam (nl)", "Amsterdam (nl)"),
            Summary("uk", "Амстердам", "Амстердам (uk)", "Амстердам (uk)"),
        ]
        link = Link("http://en.wikipedia.org/wiki/Amsterdam")
        ancestry = EntityPool(link)
        localizers = LocalizerRepository()
        sut = Populator(
            ancestry,
            [Locale("en"), Locale("nl"), Locale("uk")],
            localizers,
            m_client,
            WikipediaContributors("htps://example.com"),
            ui=NoOpUi(),
        )
        await sut.populate(link)
        localizer_en = await localizers.get("en")
        localizer_nl = await localizers.get("nl")
        localizer_uk = await localizers.get("uk")
        assert (
            localizer_en.localize(link.url) == "https://en.wikipedia.org/wiki/Amsterdam"
        )
        assert (
            localizer_nl.localize(link.url) == "https://nl.wikipedia.org/wiki/Amsterdam"
        )
        assert (
            localizer_uk.localize(link.url) == "https://uk.wikipedia.org/wiki/Амстердам"
        )
        assert localizer_en.localize(link.label) == "Amsterdam (en)"
        assert localizer_nl.localize(link.label) == "Amsterdam (nl)"
        assert localizer_uk.localize(link.label) == "Амстердам (uk)"
        assert link.media_type == html
        assert link.relationship == "external"
        assert link.description is not None
        m_client.get_translations.assert_awaited_once_with("en", "Amsterdam")
        m_client.get_summary.assert_has_awaits([
            call("en", "Amsterdam"),
            call("nl", "Amsterdam"),
            call("uk", "Амстердам"),
        ])

    async def test_populate__link_without_translations(
        self,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        m_client = mocker.patch(
            "betty.wiki.client.Client", spec=Client, new_callable=AsyncMock
        )
        m_client.get_translations.return_value = {}
        m_client.get_summary.side_effect = [
            Summary("en", "Amsterdam", "Amsterdam (en)", "Amsterdam (en)"),
            Summary("nl", "Amsterdam", "Amsterdam (nl)", "Amsterdam (nl)"),
            Summary("uk", "Амстердам", "Амстердам (uk)", "Амстердам (uk)"),
        ]
        link = Link("http://en.wikipedia.org/wiki/Amsterdam")
        ancestry = EntityPool(link)
        localizers = LocalizerRepository()
        sut = Populator(
            ancestry,
            [Locale("en"), Locale("nl"), Locale("uk")],
            localizers,
            m_client,
            WikipediaContributors("htps://example.com"),
            ui=NoOpUi(),
        )
        await sut.populate(link)
        localizer_en = await localizers.get("en")
        assert (
            localizer_en.localize(link.url) == "http://en.wikipedia.org/wiki/Amsterdam"
        )
        assert link.media_type == html
        assert link.relationship == "external"
        assert link.description is not None
        m_client.get_translations.assert_awaited_once_with("en", "Amsterdam")

    async def test_populate__link_without_wikipedia_url(
        self,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        m_client = mocker.patch(
            "betty.wiki.client.Client", spec=Client, new_callable=AsyncMock
        )
        link = Link("https://example.com")
        ancestry = EntityPool(link)
        localizers = LocalizerRepository()
        sut = Populator(
            ancestry,
            [Locale("en"), Locale("nl"), Locale("uk")],
            localizers,
            m_client,
            WikipediaContributors("htps://example.com"),
            ui=NoOpUi(),
        )
        await sut.populate(link)

    async def test_populate__should_ignore_resource_without_link_support(
        self,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        m_client = mocker.patch("betty.wiki.client.Client")
        Source("The Source")
        entity = DummyEntityOne()
        ancestry = EntityPool(entity)
        sut = Populator(
            ancestry,
            [],
            LocalizerRepository(),
            m_client,
            WikipediaContributors("htps://example.com"),
            ui=NoOpUi(),
        )
        await sut.populate(entity)

    async def test_populate__place_should_add_coordinates(
        self,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        m_client = mocker.patch(
            "betty.wiki.client.Client", spec=Client, new_callable=AsyncMock
        )
        page_language = "en"
        page_name = "Almelo"
        coordinates = Point(52.35, 6.66666667)
        m_client.get_place_coordinates.return_value = coordinates
        m_client.get_image.return_value = None
        summary = Summary("en", "Lipsum", "Lorem ipsum", "Lorem ipsum dolor sit amet")
        m_client.get_summary.return_value = summary

        wikipedia_link = Link(f"https://{page_language}.wikipedia.org/wiki/{page_name}")
        other_link = Link("https://example.com")
        place = Place(links=[wikipedia_link, other_link])
        ancestry = EntityPool(place)
        sut = Populator(
            ancestry,
            [Locale("en")],
            LocalizerRepository(),
            m_client,
            WikipediaContributors("htps://example.com"),
            ui=NoOpUi(),
        )
        await sut.populate(place)

        assert coordinates is place.coordinates

    async def test_populate_has_file_references_and_links(
        self,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        m_client = mocker.patch(
            "betty.wiki.client.Client", spec=Client, new_callable=AsyncMock
        )
        page_language = "en"
        page_name = "Almelo"
        image = Image(
            Path(__file__),
            MediaType("application/octet-stream"),
            "",
            "https://example.com",
            "example",
        )
        m_client.get_image.return_value = image
        summary = Summary("en", "Lipsum", "Lorem ipsum", "Lorem ipsum dolor sit amet")
        m_client.get_summary.return_value = summary

        link = Link(f"https://{page_language}.wikipedia.org/wiki/{page_name}")
        has_file_references_and_links = Place(links=[link])
        ancestry = EntityPool(has_file_references_and_links)
        sut = Populator(
            ancestry,
            [Locale("en")],
            LocalizerRepository(),
            m_client,
            WikipediaContributors("htps://example.com"),
            ui=NoOpUi(),
        )
        await sut.populate(has_file_references_and_links)

        file_reference = next(iter(has_file_references_and_links.files))
        assert file_reference.file.path == image.path
