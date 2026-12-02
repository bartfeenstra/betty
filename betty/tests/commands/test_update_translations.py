__lazy_modules__ = {
    "betty.app",
    "betty.asset",
    "betty.commands.update_translations",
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
from pytest_mock import MockerFixture

from betty.app import App
from betty.asset import AssetDirectoryDefinition
from betty.commands.update_translations import UpdateTranslations
from betty.console import CommandDefinition, ExitCode
from betty.test_utils.conftest import NewIsolatedApp
from betty.test_utils.console import run


class TestUpdateTranslations:
    @pytest.fixture
    async def isolated_app_with_assets(
        self, new_isolated_app: NewIsolatedApp, tmp_path: Path
    ) -> AsyncIterator[App]:
        _DUMMY = AssetDirectoryDefinition("dummy", assets=tmp_path)

        async with (
            new_isolated_app(
                plugins={
                    CommandDefinition: [UpdateTranslations],
                    AssetDirectoryDefinition: [_DUMMY],
                }
            ) as app,
            app,
        ):
            yield app

    async def test_configure__minimal(
        self, mocker: MockerFixture, isolated_app_with_assets: App, tmp_path: Path
    ) -> None:
        source = tmp_path / "source"
        source.mkdir()
        m_update_translations = mocker.patch("betty.gettext.update_translations")
        await run(
            UpdateTranslations(isolated_app_with_assets),
            "update-translations",
            "dummy",
            str(source),
        )
        m_update_translations.assert_awaited_once_with(ANY, [source], [], context=ANY)

    async def test_configure__with_exclude(
        self, mocker: MockerFixture, isolated_app_with_assets: App, tmp_path: Path
    ) -> None:
        source = tmp_path / "source"
        source.mkdir()
        excludes = [source / "exclude1", source / "exclude2", source / "exclude3"]
        for exclude in excludes:
            exclude.mkdir()
        m_update_translations = mocker.patch("betty.gettext.update_translations")
        await run(
            UpdateTranslations(isolated_app_with_assets),
            "update-translations",
            "dummy",
            str(source),
            *[arg for exclude in excludes for arg in ("--exclude", str(exclude))],
        )
        m_update_translations.assert_awaited_once_with(
            ANY, [source], list(excludes), context=ANY
        )

    async def test_configure__with_unknown_asset(
        self, isolated_app_with_assets: App, tmp_path: Path
    ) -> None:
        source = tmp_path / "source"
        source.mkdir()
        await run(
            UpdateTranslations(isolated_app_with_assets),
            "update-translations",
            "unknown-asset-id",
            str(source),
            expected_exit_code=ExitCode.ERROR_USAGE,
        )

    async def test_configure__with_asset_not_found(
        self, isolated_app_with_assets: App, tmp_path: Path
    ) -> None:
        source = tmp_path / "source"
        source.mkdir()
        await run(
            UpdateTranslations(isolated_app_with_assets),
            "update-translations",
            "dummy-not-found",
            str(source),
            expected_exit_code=ExitCode.ERROR_USAGE,
        )

    async def test_configure__with_invalid_source_directory(
        self, isolated_app_with_assets: App, tmp_path: Path
    ) -> None:
        await run(
            UpdateTranslations(isolated_app_with_assets),
            "update-translations",
            "dummy",
            str(tmp_path / "non-existent-source"),
            expected_exit_code=ExitCode.ERROR_USAGE,
        )
