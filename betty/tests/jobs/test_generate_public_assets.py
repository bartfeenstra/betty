__lazy_modules__ = {
    "betty.jobs.generate_public_assets",
    "betty.jobs.generate_www_directory",
    "betty.project",
    "betty.test_utils.conftest",
    "betty.test_utils.jinja",
    "betty.test_utils.job",
}

from betty.jobs.generate_public_assets import (
    GenerateLocalizedPublicAssets,
    GenerateStaticPublicAssets,
)
from betty.jobs.generate_www_directory import GenerateWwwDirectory
from betty.project import ProjectLocale
from betty.test_utils.conftest import NewIsolatedProject
from betty.test_utils.jinja import assert_betty_html
from betty.test_utils.job import do


class TestGenerateStaticPublicAssets:
    async def test_do(self, new_isolated_project: NewIsolatedProject) -> None:
        async with new_isolated_project() as project:
            project.locales = [
                ProjectLocale(
                    "nl-NL",
                    alias="nl",
                ),
                ProjectLocale(
                    "en-US",
                    alias="en",
                ),
            ]
            async with project:
                await do(
                    GenerateWwwDirectory(project=project),
                    GenerateStaticPublicAssets(project=project),
                )

                with open(
                    await assert_betty_html(project, "/index.html"), encoding="utf-8"
                ) as f:
                    meta_redirect = (
                        '<meta http-equiv="refresh" content="0; url=/nl/index.html">'
                    )
                    assert meta_redirect in f.read()


class TestGenerateLocalizedPublicAssets:
    async def test_do(self, new_isolated_project: NewIsolatedProject) -> None:
        async with new_isolated_project() as project:
            project.locales = [
                ProjectLocale(
                    "nl-NL",
                    alias="nl",
                ),
                ProjectLocale(
                    "en-US",
                    alias="en",
                ),
            ]
            async with project:
                await do(
                    GenerateWwwDirectory(project=project),
                    GenerateStaticPublicAssets(project=project),
                    GenerateLocalizedPublicAssets(project=project),
                )

                await assert_betty_html(project, "/nl/index.html")
                await assert_betty_html(project, "/en/index.html")
