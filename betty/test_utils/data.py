"""
Test utilities for :py:mod:`betty.data`.
"""

from __future__ import annotations

from betty.attrs.owner import OwnerAttr
from betty.datas.aggregate.record.object import Object, ObjectDefinition
from betty.datas.str import StrDefinition
from betty.freezers.init import FrozenOnInit


@ObjectDefinition(label="Dummy data")
class DummyData(Object, FrozenOnInit):
    """
    A dummy :py:class:`betty.data.Data` implementation.
    """

    value = OwnerAttr(StrDefinition(label="Value")).optional

    def __init__(self, /, value: str | None = None):
        super().__init__()
        self.value = value
