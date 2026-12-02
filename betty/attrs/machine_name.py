"""
Machine name attributes.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.attrs.owner",
    "betty.datas.aggregate.record",
    "betty.localizables.gettext",
    "betty.machine_name",
}

from typing import TYPE_CHECKING

from betty.attrs.owner import OwnerAttr
from betty.datas.aggregate.record import FieldDefinition
from betty.localizables.gettext import _
from betty.machine_name import (
    MachineName,
    ResolvableMachineName,
    machine_name_description,
)

if TYPE_CHECKING:
    from betty.attrs.common import OptionableCommonAttr
    from betty.classtools.init import Init
    from betty.localizer import AnyLocalizable


def new_machine_name_attr(
    *,
    label: AnyLocalizable | None = None,
    description: AnyLocalizable | None = None,
    frozen: bool = False,
) -> OptionableCommonAttr[Init, MachineName, ResolvableMachineName | None]:
    """
    Create an attribute containing a machine name.
    """
    return OwnerAttr(
        FieldDefinition(
            MachineName,
            label=_("Name") if label is None else label,
            description=machine_name_description
            if description is None
            else description,
        ),
        frozen=frozen,
    ).setter(MachineName)
