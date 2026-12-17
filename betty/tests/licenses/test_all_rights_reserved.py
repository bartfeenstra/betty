__lazy_modules__ = {"betty.licenses.all_rights_reserved", "betty.localizer"}

from betty.licenses.all_rights_reserved import AllRightsReserved
from betty.localizer import default_localizer


class TestAllRightsReserved:
    def test_summary(self) -> None:
        assert default_localizer.localize(AllRightsReserved().summary)

    def test_text(self) -> None:
        assert default_localizer.localize(AllRightsReserved().text)
