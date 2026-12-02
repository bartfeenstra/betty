from __future__ import annotations

__lazy_modules__ = {"betty.requirement", "betty.service"}

from betty.requirement import UnmetRequirement, check
from betty.service import ServiceLevel


async def test_check__without_requirements() -> None:
    assert await check(ServiceLevel())


async def test_check__with_unmet() -> None:
    def _requirement(_services: ServiceLevel, /) -> None:
        raise UnmetRequirement("")

    assert not await check(ServiceLevel(), _requirement)


async def test_check__with_met() -> None:
    assert await check(ServiceLevel(), lambda _: None)
