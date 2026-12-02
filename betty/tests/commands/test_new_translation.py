__lazy_modules__ = {
    "babel",
    "betty.app",
    "betty.asset",
    "betty.commands.new_translation",
    "betty.console",
    "betty.test_utils.conftest",
    "betty.test_utils.console",
    "collections.abc",
    "pathlib",
    "pytest_mock",
    "unittest.mock",
}

from collections.abc import AsyncIterator
from pathlib import Path
from unittest.mock import ANY

import pytest
from babel import Locale
from pytest_mock import MockerFixture

from betty.app import App
from betty.asset import AssetDirectoryDefinition
from betty.commands.new_translation import NewTranslation
from betty.console import CommandDefinition, ExitCode
from betty.test_utils.conftest import NewIsolatedApp
from betty.test_utils.console import run


class TestNewTranslation:
    @pytest.fixture
    async def isolated_app_with_assets(
        self, new_isolated_app: NewIsolatedApp, tmp_path: Path
    ) -> AsyncIterator[App]:
        _DUMMY = AssetDirectoryDefinition("dummy", assets=tmp_path)

        async with (
            new_isolated_app(
                plugins={
                    CommandDefinition: [NewTranslation],
                    AssetDirectoryDefinition: [_DUMMY],
                }
            ) as app,
            app,
        ):
            yield app

    async def test_configure__minimal(
        self, mocker: MockerFixture, isolated_app_with_assets: App
    ) -> None:
        locale = "nl"
        m_new_translation = mocker.patch("betty.gettext.new_translation")
        await run(
            NewTranslation(isolated_app_with_assets),
            "new-translation",
            "dummy",
            locale,
        )
        m_new_translation.assert_awaited_once_with(ANY, Locale(locale), ui=ANY)

    async def test_configure__with_unknown_asset(
        self, isolated_app_with_assets: App
    ) -> None:
        await run(
            NewTranslation(isolated_app_with_assets),
            "new-translation",
            "unknown-asset-id",
            "nl-NL",
            expected_exit_code=ExitCode.ERROR_USAGE,
        )

    async def test_configure__with_invalid_locale(
        self, isolated_app_with_assets: App
    ) -> None:
        await run(
            NewTranslation(isolated_app_with_assets),
            "new-translation",
            "dummy",
            "",
            expected_exit_code=ExitCode.ERROR_USAGE,
        )
