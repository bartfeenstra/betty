__lazy_modules__ = {
    "betty.jobs.generate_logo",
    "betty.jobs.generate_www_directory",
    "betty.project",
    "betty.test.entity",
    "betty.test.job",
}

from betty.jobs.generate_logo import GenerateLogo
from betty.jobs.generate_www_directory import GenerateWwwDirectory
from betty.project import Project
from betty.test.entity import DummyEntityOne
from betty.test.job import do


class TestGenerateLogo:
    async def test_do(self, isolated_project: Project) -> None:
        DummyEntityOne()
        await do(
            GenerateWwwDirectory(project=isolated_project),
            GenerateLogo(project=isolated_project),
        )
        assert (isolated_project.www_directory / "logo.png").is_file()
