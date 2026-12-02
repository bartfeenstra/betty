from __future__ import annotations

__lazy_modules__ = {
    "betty.entities.file",
    "betty.entities.file_reference",
    "betty.test_utils.associations.has_file_references",
    "pathlib",
}

from pathlib import Path
from typing import TYPE_CHECKING, override

import pytest

from betty.entities.file import File
from betty.entities.file_reference import FileReference
from betty.test_utils.associations.has_file_references import (
    DummyHasFileReferences,
)
from betty.test_utils.entity import EntityTestBase

if TYPE_CHECKING:
    from betty.entity import Entity


class TestFileReference(EntityTestBase):
    @override
    @pytest.fixture
    def sut(self) -> Entity:
        return FileReference(DummyHasFileReferences(), File(Path()))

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
