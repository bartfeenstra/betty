__lazy_modules__ = {
    "betty.functools",
    "betty.test.user.ui",
    "pathlib",
    "pytest_mock",
    "requests",
}

from pathlib import Path

import pytest
import requests
from pytest_mock import MockerFixture
from requests import Response

from betty.functools import Do
from betty.servers.documentation import DocumentationServer
from betty.test.coverage import covers
from betty.test.user.ui import StaticUi
from betty.tests.conftest import Duration


class TestDocumentationServer:
    @pytest.mark.duration(Duration.MINUTES)
    @pytest.mark.sphinx
    @pytest.mark.timeout(600)
    @covers(DocumentationServer.stop)
    async def test_start(self, mocker: MockerFixture, tmp_path: Path) -> None:
        mocker.patch("webbrowser.open_new_tab")
        async with DocumentationServer(tmp_path, ui=StaticUi()) as server:

            def _assert_response(response: Response) -> None:
                assert response.status_code == 200
                assert "Betty" in response.content.decode("utf-8")

            await Do(requests.get, server.public_url).until(_assert_response)
