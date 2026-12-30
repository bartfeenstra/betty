"""
Test utilities for :py:mod:`betty.service_providers.maps`.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.entities.place",
    "betty.entities.place_name",
    "betty.project",
    "betty.project.generate",
    "betty.servers",
    "betty.service_provider",
    "betty.service_providers.maps",
    "betty.test",
    "geopy",
    "pathlib",
    "playwright.async_api",
    "re",
    "shutil",
}

import re  # noqa: I001
from pathlib import Path
from shutil import copytree
from typing import TYPE_CHECKING, Final, final

import pytest
from geopy import Point
from playwright.async_api import Page, expect

from betty.classtools.mixin import mixin
from betty.entities.place import Place
from betty.entities.place_name import PlaceName
from betty.project import Project
from betty.project.generate import generate
from betty.servers import project_builtin
from betty.service_provider import (
    ServiceProviderDefinition,
    ServiceProviderManufacturer,
)
from betty.service_providers.maps import Maps
from betty.test import AbstractMethod
from betty.tests.conftest import playwright_test, webpack_test

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Iterable

    from betty.definition.id import ResolvableId
    from betty.server import Server

_place_id: Final[str] = "my-first-place"
_place_name: Final[str] = "My First Place"


@final
@mixin
class MapsTestMixin:
    """
    A mixin for testing maps.
    """

    @classmethod
    def get_other_extensions(cls) -> Iterable[ResolvableId[ServiceProviderDefinition]]:
        """
        Get the other extensions to enable while performing the tests.

        This is meant to test maps functionality against other extensions that modify maps behavior, such as themes.
        """
        raise AbstractMethod

    @final
    @pytest.fixture(scope="class")
    @classmethod
    async def server(cls) -> AsyncIterator[Server]:
        """
        Serve a test page with a map, navigate to it, and return the Playwright Page fixture.
        """
        async with Project.new_isolated() as project:
            project.ancestry.add(
                Place(
                    id=_place_id,
                    coordinates=Point(52.37277778, 4.89361111),
                    names=[PlaceName(_place_name)],
                ),
            )
            Project.service_providers.add_init_plugins(
                project,
                Maps,
                *map(ServiceProviderManufacturer.resolve, cls.get_other_extensions()),
            )
            async with project:
                copytree(
                    Path(__file__).parent / "maps_assets",
                    project.asset_directory,
                )
                await generate(project)
                async with await project_builtin.ProjectBuiltinServer.new(
                    project
                ) as server:
                    yield server

    @final
    @playwright_test
    @webpack_test
    async def test_ui(self, page: Page, server: Server) -> None:
        """
        Test maps' web user interface.
        """
        await page.goto(f"{server.public_url}/map.html")
        map_element = page.locator(".map")

        full_screen_button = map_element.locator(".map-control-full-screen button")
        await full_screen_button.click()
        await expect(page.locator(".map:fullscreen")).to_be_visible()
        await full_screen_button.click()
        await expect(page.locator(".map:fullscreen")).not_to_be_visible()

        zoom_in_button = map_element.locator(".map-control-zoom-in button")
        await zoom_in_button.click()

        zoom_out_button = map_element.locator(".map-control-zoom-out button")
        await zoom_out_button.click()

        map_width, map_height = await map_element.evaluate(
            "mapElement => [mapElement.getBoundingClientRect().width, mapElement.getBoundingClientRect().height]"
        )
        await map_element.click(position={"x": map_width / 2, "y": map_height / 2})
        selected_place = map_element.locator(".map-selected-place")
        await expect(selected_place).to_have_class(
            re.compile("map-selected-place-visible")
        )
        await expect(selected_place).to_contain_text(_place_name)
        selected_place_close_button = selected_place.locator(
            ".map-selected-place-close"
        )
        await selected_place_close_button.click()
        await expect(selected_place).not_to_have_class(
            re.compile("map-selected-place-visible")
        )
