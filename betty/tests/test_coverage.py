from inspect import isclass, isfunction
from types import ModuleType
from typing import Any

import pytest

from betty.test_utils.coverage import (
    Coverage,
    CoverageFailure,
    MemberFinder,
    Missings,
    RootFinder,
    is_module,
    is_private,
)


def _class_is_not_test(value: Any, /) -> bool:
    return isclass(value) and not value.__name__.startswith("Test")


def _function_is_not_test(value: Any, /) -> bool:
    return isfunction(value) and not value.__name__.startswith("test_")


class TestCoverage:
    async def test(self, subtests: pytest.Subtests) -> None:
        try:
            await Coverage(
                sources=RootFinder(
                    "betty",
                    [
                        MemberFinder(ModuleType, isclass, isfunction),
                        # @todo Verify this matches methods
                        MemberFinder(type, isfunction),
                    ],
                    # @todo Ignorers must return a reason!
                    [
                        is_private,
                        is_module("betty.test_utils", "betty.tests"),
                    ],
                ),
                tests=RootFinder(
                    "betty.tests",
                    [
                        MemberFinder(ModuleType, isclass, isfunction),
                        # @todo Verify this matches methods
                        MemberFinder(type, isfunction),
                    ],
                    [
                        is_private,
                        _class_is_not_test,
                        _function_is_not_test,
                    ],
                ),
                missings=_missings,
            ).test()
        except* CoverageFailure as failures:
            for file in sorted(failures):
                for error in sorted(failures[file]):
                    with subtests.test():  # pragma: no cover
                        raise AssertionError(error) from None


# @todo Finish this baseline.
_missings: Missings = {}
