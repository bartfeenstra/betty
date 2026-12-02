"""
File system path data.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.assertions.path",
    "betty.localizables.gettext",
    "betty.porters.callback",
}

from pathlib import Path
from typing import final

from betty.assertions.path import assert_path
from betty.data import DataDefinition
from betty.localizables.gettext import _
from betty.porters.callback import CallbackPorter


@final
class PathDefinition(DataDefinition[Path]):
    """
    A file system path definition.
    """

    def __init__(self):
        super().__init__(
            label=_("Path"), porter=CallbackPorter[Path](assert_path(), str)
        )
