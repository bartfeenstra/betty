from __future__ import annotations

__lazy_modules__ = {
    "betty.entities.note",
    "betty.localizer",
    "betty.test_utils.associations.has_notes",
}

from betty.entities.note import Note
from betty.localizer import default_localizer
from betty.test_utils.associations.has_notes import DummyHasNotes


class TestNote:
    def test___init____with_entity(self) -> None:
        entity = DummyHasNotes()
        sut = Note("Betty wrote this.", entity=entity)
        assert sut.entity is entity

    def test_id(self) -> None:
        sut = Note("Betty wrote this.", id="my-first-note")
        assert sut.id == "my-first-note"

    def test_label(self) -> None:
        assert (
            default_localizer.localize(Note("Betty wrote this.").label)
            == "Betty wrote this."
        )

    def test_text(self) -> None:
        text = "Betty wrote this."
        sut = Note(text)
        assert sut.text == text

    def test_entity(self) -> None:
        entity = DummyHasNotes()
        sut = Note("-")
        sut.entity = entity
        assert sut.entity is entity
