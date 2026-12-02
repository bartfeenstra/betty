"""
Test utilities for :py:mod:`betty.serialize`.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.serialize", "betty.test_utils"}

from typing import TYPE_CHECKING

import pytest

from betty.serialize import Serializer
from betty.test_utils import AbstractMethod

if TYPE_CHECKING:
    from betty.portable import PortableData


class SerializerTestBase[SerializerT: Serializer]:
    """
    A base class for testing :py:class:`betty.serialize.Serializer` implementations.
    """

    @pytest.fixture
    def sut(self) -> type[SerializerT]:
        """
        Provide the system(s) under test.
        """
        raise AbstractMethod

    @pytest.mark.parametrize(
        "portable",
        [
            True,
            False,
            None,
            "abc",
            123,
            {},
            {"key": "value"},
            [],
            ["value"],
        ],
    )
    def test_dump_and_load(self, portable: PortableData, sut: SerializerT) -> None:
        """
        Tests :py:meth:`betty.serialize.Serializer.load` and :py:meth:`betty.serialize.Serializer.dump` implementations.
        """
        assert sut.load(sut.dump(portable)) == portable

    def test_load(self) -> None:
        """
        Satisfy :py:class:`betty.tests.coverage.test_coverage.TestCoverage`.
        """
