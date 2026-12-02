"""
Test utilities for :py:mod:`betty.data`.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.data", "betty.importlib", "betty.localizer", "typing"}

from typing import Any

import pytest

from betty.attrs.owner import OwnerAttr
from betty.data import Data
from betty.datas.aggregate.record.object import Object, ObjectDefinition
from betty.datas.str import StrDefinition
from betty.freezers.init import FrozenOnInit
from betty.importlib import fully_qualified_name
from betty.localizer import default_localizer


class DataTestBase[DataT: Data]:
    """
    A base class for testing :py:class:`betty.data.Data` subclasses.
    """

    sut_cls: type[DataT]
    """
    The system under test.
    """

    def test_cls_docstring(self) -> None:
        """
        Test the class's docstring.
        """
        docstring = self.sut_cls.__doc__
        assert docstring, "Failed asserting that the class has a docstring"
        directive = f".. data:: {fully_qualified_name(self.sut_cls)}"
        assert directive in docstring, (
            f"Failed to find `{directive}` in the class's docstring"
        )

    def test_data__samples__should_provide_at_least_one(self) -> None:
        """
        Tests that the data definition provides at least one sample.
        """
        assert list(self.sut_cls.definition.samples), (
            "Failed asserting that at least one sample is provided"
        )

    def test_data__porter__with_samples(self, subtests: pytest.Subtests) -> None:
        """
        Tests that the data definition can consistently dump and load its samples.
        """
        porter = self.sut_cls.definition.porter
        for sample in self.sut_cls.definition.samples:
            with subtests.test(str(default_localizer.localize(sample.label))):
                portable = self.sut_cls.definition.porter.dump(sample.subject)
                loaded = porter.load(portable)
                dumped = porter.dump(loaded)
                assert porter.dump(loaded) == dumped, (
                    f'Failed asserting that repeatedly loading and dumping sample "{default_localizer.localize(sample.label)}" keeps producing the same portable data'
                )
                for other_sample in self.sut_cls.definition.samples:
                    if other_sample is sample:
                        continue
                    assert porter.dump(other_sample.subject) != dumped, (
                        f'Failed asserting that sample "{default_localizer.localize(sample.label)}" instance is not equal to sample "{default_localizer.localize(other_sample.label)}"'
                    )

    @pytest.mark.parametrize(
        "other",
        [
            object,
            object(),
            True,
            False,
            None,
            123,
            "abc",
            [],
            {},
        ],
    )
    def test___eq____with_non_data_other(
        self, other: Any, subtests: pytest.Subtests
    ) -> None:
        """
        Tests :py:meth:`object.__eq__` implementations with values that do not subclass :py:class:`betty.data.Data`.
        """
        for sample in self.sut_cls.definition.samples:
            with subtests.test(str(default_localizer.localize(sample.label))):
                assert sample.subject != other

    def test___eq____with_samples(self, subtests: pytest.Subtests) -> None:
        """
        Tests :py:meth:`object.__eq__` implementations with the data definition's samples.
        """
        for sample in self.sut_cls.definition.samples:
            with subtests.test(str(default_localizer.localize(sample.label))):
                subject = sample.subject
                assert subject == subject, (
                    f'Failed asserting that sample "{default_localizer.localize(sample.label)}" instance is equal to itself'
                )
                for other_sample in self.sut_cls.definition.samples:
                    if other_sample is sample:
                        continue
                    assert subject != other_sample.subject, (
                        f'Failed asserting that sample "{default_localizer.localize(sample.label)}" instance is not equal to sample "{default_localizer.localize(other_sample.label)}"'
                    )

    def test__freeze(self) -> None:
        """
        Tests :py:meth:`betty.frozen.Freezable.freeze` implementations with the data definition's samples.
        """
        for sample in self.sut_cls.definition.samples:
            sample.subject.freeze()


@ObjectDefinition(label="Dummy data")
class DummyData(Object, FrozenOnInit):
    """
    A dummy :py:class:`betty.data.Data` implementation.
    """

    value = OwnerAttr(StrDefinition(label="Value")).optional

    def __init__(self, /, value: str | None = None):
        super().__init__()
        self.value = value
