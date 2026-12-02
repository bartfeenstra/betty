__lazy_modules__ = {
    "betty.app",
    "betty.commands.demo",
    "betty.console",
    "betty.project",
    "betty.servers.no_op",
    "betty.test_utils.console",
    "pathlib",
    "pytest_mock",
}

from pathlib import Path

import pytest
from pytest_mock import MockerFixture

from betty.app import App
from betty.commands.demo import Demo
from betty.console import ExitCode
from betty.project import Project
from betty.servers.no_op import NoOpServer
from betty.test_utils.console import run


@pytest.mark.usefixtures("demo_project_aioresponses")
class TestDemo:
    async def test_configure__minimal(
        self, mocker: MockerFixture, isolated_app: App
    ) -> None:
        mocker.patch(
            "betty.commands.demo:Demo._wait_forever",
            side_effect=KeyboardInterrupt,
        )
        mocker.patch("betty.servers.demo.DemoServer", new=NoOpServer)

        await run(Demo(isolated_app), "demo", expected_exit_code=ExitCode.USER_QUIT)

    async def test_configure__with_path(
        self, mocker: MockerFixture, isolated_app: App, tmp_path: Path
    ) -> None:
        m_generate_with_cleanup = mocker.patch(
            "betty.demo.generate.generate_with_cleanup"
        )

        project_directory = tmp_path / "project"

        await run(Demo(isolated_app), "demo", "--path", str(project_directory))

        m_generate_with_cleanup.assert_called_once()

    async def test_configure__with_path_and_url(
        self, mocker: MockerFixture, isolated_app: App, tmp_path: Path
    ) -> None:
        m_generate_with_cleanup = mocker.patch(
            "betty.demo.generate.generate_with_cleanup"
        )

        project_directory = tmp_path / "project"
        url = "https://betty.example.com"

        await run(
            Demo(isolated_app), "demo", "--path", str(project_directory), "--url", url
        )

        m_generate_with_cleanup.assert_called_once()
        assert len(m_generate_with_cleanup.call_args.args) == 1
        project = m_generate_with_cleanup.call_args.args[0]
        assert isinstance(project, Project)
        assert project.url == url
