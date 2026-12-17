__lazy_modules__ = {"betty.jobs.no_op", "betty.test.job"}

from betty.jobs.no_op import NoOpJob
from betty.test.job import do


class TestNoOpJob:
    async def test_do(self) -> None:
        await do(NoOpJob(""))
