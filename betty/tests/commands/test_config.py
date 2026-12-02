__lazy_modules__ = {
    "babel",
    "betty.app",
    "betty.commands.config",
    "betty.portable.file",
    "betty.serializers.json",
    "betty.test_utils.console",
    "pathlib",
    "pytest_mock",
}

from pathlib import Path

from babel import Locale
from pytest_mock import MockerFixture

from betty.app import App, AppConfig
from betty.commands.config import Config
from betty.portable.file import assert_load_file
from betty.serializers.json import Json
from betty.test_utils.console import run


class TestConfig:
    async def test_configure__with_locale(
        self, mocker: MockerFixture, isolated_app: App, tmp_path: Path
    ) -> None:
        configuration_file = tmp_path / "app.json"
        mocker.patch("betty.app.AppConfig.file", new=configuration_file)

        locale = "nl"
        await run(Config(isolated_app), "config", "--locale", locale)
        configuration = AppConfig.definition.porter.load(
            assert_load_file(serializers=[Json()])(configuration_file)
        )
        assert configuration.locale == Locale(locale)
