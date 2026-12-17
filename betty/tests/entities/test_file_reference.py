from __future__ import annotations

__lazy_modules__ = {
    "betty.entities.file",
    "betty.entities.file_reference",
    "betty.test_utils.associations.has_file_references",
    "pathlib",
}

from pathlib import Path

from betty.entities.file import File
from betty.entities.file_reference import FileReference
from betty.test_utils.associations.has_file_references import DummyHasFileReferences


class TestFileReference:
    def test_focus(self) -> None:
        sut = FileReference(DummyHasFileReferences(), File(Path()))
        focus = (1, 2, 3, 4)
        sut.focus = focus
        assert sut.focus == focus

    def test_file(self) -> None:
        file = File(Path())
        sut = FileReference(DummyHasFileReferences(), file)
        assert sut.file is file

    def test_referee(self) -> None:
        referee = DummyHasFileReferences()
        sut = FileReference(referee, File(Path()))
        assert sut.referee is referee
