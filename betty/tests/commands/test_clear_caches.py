__lazy_modules__ = {
    "betty.app",
    "betty.commands.clear_caches",
    "betty.file",
    "betty.project",
    "betty.service",
    "betty.stores.file",
    "betty.test_utils.conftest",
    "betty.test_utils.console",
    "betty.test_utils.user.ui",
    "betty.user.ui",
    "collections.abc",
    "contextlib",
    "json",
    "pathlib",
    "pytest_mock",
}

from collections.abc import AsyncGenerator, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from json import dumps
from pathlib import Path

import pytest
from pytest_mock import MockerFixture

from betty.app import App
from betty.commands.clear_caches import ClearCaches
from betty.file import write
from betty.project import Project, ProjectConfig
from betty.service import Service
from betty.stores.file import TransientBinaryFileStore, TransientPickledFileStore
from betty.test_utils.conftest import NewIsolatedApp, NewIsolatedProject
from betty.test_utils.console import run
from betty.test_utils.user.ui import StaticUi
from betty.user.ui import Ui

type AssertAppCacheDirectories = Callable[
    [bool, Ui | None], AbstractAsyncContextManager[App]
]
type AssertProjectCacheDirectories = Callable[
    [bool, App], AbstractAsyncContextManager[Project]
]


class TestClearCaches:
    @pytest.fixture
    def assert_app_cache_directories(
        self, new_isolated_app: NewIsolatedApp, mocker: MockerFixture, tmp_path: Path
    ) -> AssertAppCacheDirectories:
        @asynccontextmanager
        async def _assert_app_cache_directories(
            expected: bool, ui: Ui | None = None, /
        ) -> AsyncGenerator[App]:
            app_cache_directory = tmp_path / "app-cache"
            app_binary_file_cache_directory = tmp_path / "app-binary-file-cache"
            legacy_cache_directory = tmp_path / "legacy-cache"
            legacy_cache_directory.mkdir()
            mocker.patch(
                "betty.commands.clear_caches._legacy_cache_directory",
                legacy_cache_directory,
            )
            legacy_cache_item = legacy_cache_directory / "item"
            legacy_cache_item.touch()

            app = App(
                binary_file_cache=TransientBinaryFileStore(
                    app_binary_file_cache_directory
                ),
                ui=ui,
            )
            App.cache.override(
                app, Service(TransientPickledFileStore(app_cache_directory))
            )
            async with app:
                cache_key = "my-first-app-cache-item"
                binary_file_cache_key = "my-first-app-binary-file-cache-item"

                await app.cache.set(cache_key, "My First App Cache Item")
                assert await app.cache.has(cache_key)
                await app.binary_file_cache.set(
                    binary_file_cache_key, b"My First App Binary File Cache Item"
                )
                assert await app.binary_file_cache.has(binary_file_cache_key)

                yield app

                assert await app.cache.has(cache_key) is expected
                assert (
                    await app.binary_file_cache.has(binary_file_cache_key) is expected
                )
            assert legacy_cache_item.exists() is expected

        return _assert_app_cache_directories

    @pytest.fixture
    def assert_project_cache_directories(
        self, new_isolated_project: NewIsolatedProject, tmp_path: Path
    ) -> AssertProjectCacheDirectories:
        @asynccontextmanager
        async def _assert_project_cache_directories(
            expected: bool, app: App, /
        ) -> AsyncGenerator[Project]:
            project_directory = tmp_path / "project"

            project_directory.mkdir()
            await write(
                project_directory / "betty.json",
                dumps(
                    ProjectConfig.definition.porter.dump(
                        ProjectConfig(title="Betty", url="https://example.com")
                    )
                ),
            )

            async with Project(
                app=app,
                directory=project_directory,
                title="-",
                url="https://example.com",
            ) as project:
                cache_key = "my-first-project-cache-item"
                binary_file_cache_key = "my-first-project-binary-file-cache-item"

                await project.cache.set(cache_key, "My First Project Cache Item")
                assert await project.cache.has(cache_key)
                await project.binary_file_cache.set(
                    binary_file_cache_key,
                    b"My First Project Binary File Cache Item",
                )
                assert await project.binary_file_cache.has(binary_file_cache_key)

                yield project

                assert await project.cache.has(cache_key) is expected
                assert (
                    await project.binary_file_cache.has(binary_file_cache_key)
                    is expected
                )

        return _assert_project_cache_directories

    async def test_configure__without_confirmation(
        self, assert_app_cache_directories: AssertAppCacheDirectories
    ) -> None:
        user = StaticUi(confirmations=[False])
        async with assert_app_cache_directories(True, user) as app:
            await run(ClearCaches(app), "clear-caches")

    async def test_configure__with_confirmation(
        self, assert_app_cache_directories: AssertAppCacheDirectories
    ) -> None:
        user = StaticUi(confirmations=[True])
        async with assert_app_cache_directories(False, user) as app:
            await run(ClearCaches(app), "clear-caches")

    async def test_configure__with_yes(
        self, assert_app_cache_directories: AssertAppCacheDirectories
    ) -> None:
        async with assert_app_cache_directories(False, None) as app:
            await run(ClearCaches(app), "clear-caches", "--yes")

    async def test_configure__with_project_without_confirmation(
        self,
        assert_app_cache_directories: AssertAppCacheDirectories,
        assert_project_cache_directories: AssertProjectCacheDirectories,
    ) -> None:
        user = StaticUi(confirmations=[False])
        async with (
            assert_app_cache_directories(True, user) as app,
            assert_project_cache_directories(True, app) as project,
        ):
            await run(
                ClearCaches(app),
                "clear-caches",
                "--project",
                str(project.directory / "betty.json"),
            )

    async def test_configure__with_project_with_confirmation(
        self,
        assert_app_cache_directories: AssertAppCacheDirectories,
        assert_project_cache_directories: AssertProjectCacheDirectories,
    ) -> None:
        user = StaticUi(confirmations=[True])
        async with (
            assert_app_cache_directories(False, user) as app,
            assert_project_cache_directories(False, app) as project,
        ):
            await run(
                ClearCaches(app),
                "clear-caches",
                "--project",
                str(project.directory / "betty.json"),
            )

    async def test_configure__with_project_with_yes(
        self,
        assert_app_cache_directories: AssertAppCacheDirectories,
        assert_project_cache_directories: AssertProjectCacheDirectories,
    ) -> None:
        async with (
            assert_app_cache_directories(False, None) as app,
            assert_project_cache_directories(False, app) as project,
        ):
            await run(
                ClearCaches(app),
                "clear-caches",
                "--yes",
                "--project",
                str(project.directory / "betty.json"),
            )
