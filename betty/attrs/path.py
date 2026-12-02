"""
File system path attributes.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.assertions.path",
    "betty.attrs.owner",
    "betty.datas.aggregate.record",
    "betty.datas.path",
}

from typing import TYPE_CHECKING

from betty.assertions.path import assert_path
from betty.attrs.owner import OwnerAttr
from betty.datas.aggregate.record import FieldDefinition
from betty.datas.path import PathDefinition

if TYPE_CHECKING:
    from pathlib import Path

    from betty.attrs.common import OptionableCommonAttr
    from betty.classtools.init import Init
    from betty.localizer import AnyLocalizable
    from betty.pathlib import StrPath


def new_path_attr(
    *, label: AnyLocalizable | None = None, description: AnyLocalizable | None = None
) -> OptionableCommonAttr[Init, Path, StrPath]:
    """
    An attribute containing a file system path.
    """
    return OwnerAttr(
        FieldDefinition(PathDefinition(), label=label, description=description)
    ).setter(assert_path())
