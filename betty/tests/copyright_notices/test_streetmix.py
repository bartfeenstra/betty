__lazy_modules__ = {"betty.copyright_notices.streetmix", "betty.localizer"}

from betty.copyright_notices.streetmix import Streetmix
from betty.localizer import default_localizer


class TestStreetmix:
    def test_summary(self) -> None:
        assert default_localizer.localize(Streetmix().summary)

    def test_text(self) -> None:
        assert default_localizer.localize(Streetmix().text)

    def test_url(self) -> None:
        assert default_localizer.localize(Streetmix().url)
