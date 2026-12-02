from __future__ import annotations

__lazy_modules__ = {"betty.entities.note", "betty.test_utils.associations.has_notes"}

from betty.entities.note import Note
from betty.test_utils.associations.has_notes import DummyHasNotes


class TestHasNotes:
    def test_notes(self) -> None:
        note = Note("-")
        sut = DummyHasNotes(notes=[note])
        assert list(sut.notes) == [note]
