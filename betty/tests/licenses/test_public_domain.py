__lazy_modules__ = {"betty.licenses.public_domain", "betty.localizer"}

from betty.licenses.public_domain import PublicDomain
from betty.localizer import default_localizer


class TestPublicDomain:
    def test_summary(self) -> None:
        assert default_localizer.localize(PublicDomain().summary)

    def test_text(self) -> None:
        assert default_localizer.localize(PublicDomain().text)
