__lazy_modules__ = {"betty.jobs.sleep", "betty.test.job"}

from betty.jobs.sleep import Sleep
from betty.test.job import do


class TestSleep:
    async def test_do(self) -> None:
        await do(Sleep("", 0))
