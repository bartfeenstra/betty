from __future__ import annotations

__lazy_modules__ = {
    "betty.entities.file",
    "betty.entities.file_reference",
    "betty.entities.note",
    "betty.localizer",
    "betty.media_types",
    "betty.privacy",
    "betty.test_utils.associations.has_file_references",
    "pathlib",
    "tempfile",
}

from pathlib import Path
from tempfile import NamedTemporaryFile

from betty.entities.file import File
from betty.entities.file_reference import FileReference
from betty.entities.note import Note
from betty.localizer import default_localizer
from betty.media_types import plain_text
from betty.privacy import Privacy
from betty.test_utils.associations.has_file_references import DummyHasFileReferences


class TestFile:
    def test_id(self) -> None:
        sut = File(Path(__file__), id="my-first-file")
        assert sut.id == "my-first-file"

    def test_label__minimal(self) -> None:
        assert default_localizer.localize(File(__file__).label)

    def test_label__with_description(self) -> None:
        assert (
            default_localizer.localize(
                File(__file__, description="My First File").label
            )
            == "My First File"
        )

    def test_name__with_name(self, tmp_path: Path) -> None:
        name = "a-file.a-suffix"
        sut = File(
            tmp_path / "file",
            name=name,
        )
        assert sut.name == name

    def test_private(self) -> None:
        sut = File(Path(__file__))
        assert sut.privacy is Privacy.UNDETERMINED
        sut.private = True
        assert sut.private is True

    def test_media_type(self) -> None:
        sut = File(Path(__file__))
        assert sut.media_type is None
        media_type = plain_text
        sut.media_type = media_type
        assert sut.media_type == media_type

    def test_path__with_path(self) -> None:
        with NamedTemporaryFile() as f:
            file_path = Path(f.name)
            sut = File(
                id="my-first-file",
                path=file_path,
            )
            assert sut.path == file_path

    def test_path__with_str(self) -> None:
        with NamedTemporaryFile() as f:
            sut = File(
                id="my-first-file",
                path=Path(f.name),
            )
            assert sut.path == Path(f.name)

    def test_description(self) -> None:
        sut = File(Path(__file__))
        assert not sut.description
        description = "Hi, my name is Betty!"
        sut.description = description
        assert sut.description == description

    def test_notes(self) -> None:
        sut = File(Path(__file__))
        assert list(sut.notes) == []
        notes = [Note("-"), Note("-")]
        sut.notes = notes
        assert list(sut.notes) == notes

    def test_referees(self) -> None:
        sut = File(Path(__file__))
        assert list(sut.referees) == []

        entity_one = DummyHasFileReferences()
        entity_two = DummyHasFileReferences()
        FileReference(entity_one, sut)
        FileReference(entity_two, sut)
        assert [file_reference.referee for file_reference in sut.referees] == [
            entity_one,
            entity_two,
        ]

    def test_citations(self) -> None:
        sut = File(Path(__file__))
        assert list(sut.citations) == []
