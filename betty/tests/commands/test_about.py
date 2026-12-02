__lazy_modules__ = {
    "betty.commands.about",
    "betty.file",
    "betty.project",
    "betty.test_utils.conftest",
    "betty.test_utils.console",
    "betty.uis.console",
    "json",
    "pathlib",
}

from json import dumps
from pathlib import Path

from betty.commands.about import About
from betty.file import write
from betty.project import ProjectConfig
from betty.test_utils.conftest import NewIsolatedApp
from betty.test_utils.console import run
from betty.uis.console import Console


class TestAbout:
    async def test_configure(self, new_isolated_app: NewIsolatedApp) -> None:
        async with new_isolated_app(ui=Console()) as app, app:
            result = await run(About(app), "about")
            assert "Betty" in result.stdout

    async def test_configure__with_project(
        self, new_isolated_app: NewIsolatedApp, tmp_path: Path
    ) -> None:
        async with new_isolated_app(ui=Console()) as app, app:
            configuration = ProjectConfig(title="Betty", url="https://example.com")
            await write(
                tmp_path / "betty.json",
                dumps(configuration.definition.porter.dump(configuration)),
            )
            result = await run(
                About(app), "about", "--project", str(tmp_path / "betty.json")
            )
            assert "Betty" in result.stdout
