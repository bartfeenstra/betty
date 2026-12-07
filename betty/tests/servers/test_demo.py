from __future__ import annotations

__lazy_modules__ = {"betty.functools", "requests"}

from typing import TYPE_CHECKING

import pytest
import requests
from requests import Response

from betty.functools import Do
from betty.servers.demo import DemoServer
from betty.test.coverage import covers
from betty.tests.conftest import Duration

if TYPE_CHECKING:
    from pytest_mock import MockerFixture

    from betty.test.conftest import NewIsolatedApp


@pytest.mark.usefixtures("demo_project_aioresponses")
class TestDemoServer:
    @pytest.mark.duration(Duration.MINUTES)
    @covers(DemoServer.stop)
    async def test_start(
        self, mocker: MockerFixture, new_isolated_app: NewIsolatedApp
    ) -> None:
        m_generate_with_cleanup = mocker.patch(
            "betty.demo.generate.generate_with_cleanup"
        )
        mocker.patch("webbrowser.open_new_tab")
        async with new_isolated_app() as app, app, DemoServer(app) as server:

            def _assert_response(response: Response) -> None:
                assert response.status_code == 200

            await Do(requests.get, server.public_url).until(_assert_response)
        m_generate_with_cleanup.assert_awaited_once()
