from __future__ import annotations

__lazy_modules__ = {"betty.attrs.privacy"}

import pytest

from betty.attrs.privacy import HasPrivacy
from betty.privacy import Privacy


class TestHasPrivacy:
    @pytest.mark.parametrize(
        ("expected", "privacy"),
        [
            (Privacy.UNDETERMINED, Privacy.UNDETERMINED),
            (Privacy.PUBLIC, Privacy.PUBLIC),
            (Privacy.PRIVATE, Privacy.PRIVATE),
        ],
    )
    def test___init__(self, expected: Privacy, privacy: Privacy) -> None:
        sut = HasPrivacy(privacy=privacy)
        assert sut.privacy is expected

    def test_privacy(self) -> None:
        sut = HasPrivacy()
        privacy = Privacy.PUBLIC
        sut.privacy = privacy
        assert sut.privacy is privacy
        del sut.privacy
        assert sut.privacy is Privacy.UNDETERMINED

    def test_own_privacy(self) -> None:
        sut = HasPrivacy()
        privacy = Privacy.PUBLIC
        sut.privacy = privacy
        assert sut.own_privacy is privacy

    def test_public(self) -> None:
        sut = HasPrivacy()
        sut.public = True
        assert sut.public
        assert sut.privacy is Privacy.PUBLIC

    def test_private(self) -> None:
        sut = HasPrivacy()
        sut.private = True
        assert sut.private
        assert sut.privacy is Privacy.PRIVATE
