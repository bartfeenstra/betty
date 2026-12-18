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
from betty.servers.builtin import BuiltinServer
from betty.test.coverage import covers
from betty.test.user.ui import StaticUi
from betty.tests.conftest import Duration


class TestBuiltinServer:
    @pytest.mark.parametrize(
        "root_path",
        [
            "",
            "/some/root/path",
        ],
    )
    @pytest.mark.duration(Duration.MINUTES)
    @covers(BuiltinServer.stop)
    async def test_start(
        self, root_path: str, mocker: MockerFixture, tmp_path: Path
    ) -> None:
        mocker.patch("webbrowser.open_new_tab")
        content = "Hello, and welcome to my site!"
        www_directory = tmp_path / "www"
        www_directory.mkdir()
        with open(www_directory / "index.html", "w", encoding="utf-8") as f:
            f.write(content)
        async with BuiltinServer(
            www_directory, root_path=root_path, ui=StaticUi()
        ) as server:

            def _assert_response(response: Response) -> None:
                assert response.status_code == 200
                assert content == response.content.decode("utf-8")
                assert response.headers["Cache-Control"] == "no-cache"

            await Do(requests.get, server.public_url).until(_assert_response)
