__lazy_modules__ = {"betty.copyright_notices.project_author", "betty.localizer"}

from betty.copyright_notices.project_author import ProjectAuthor
from betty.localizer import default_localizer


class TestProjectAuthor:
    def test_summary(self) -> None:
        assert "I am Groot" in default_localizer.localize(
            ProjectAuthor("I am Groot").summary
        )

    def test_text(self) -> None:
        assert "I am Groot" in default_localizer.localize(
            ProjectAuthor("I am Groot").text
        )
