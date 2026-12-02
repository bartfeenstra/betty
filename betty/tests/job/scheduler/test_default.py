from __future__ import annotations

__lazy_modules__ = {
    "betty.job",
    "betty.job.scheduler.default",
    "betty.jobs.no_op",
    "betty.uis.no_op",
}

from typing import TYPE_CHECKING, override

import pytest

from betty.job import Context
from betty.job.scheduler.default import DefaultScheduler
from betty.jobs.no_op import NoOpJob
from betty.progress import Progress
from betty.test_utils.job.scheduler import SchedulerTestBase
from betty.uis.no_op import NoOpUi

if TYPE_CHECKING:
    from betty.job.scheduler import Scheduler


class _Progress(Progress):
    def __init__(self):
        self.total = 0

    @override
    async def add(self, add: int = 1, /) -> None:
        self.total += add

    @override
    async def done(self, done: int = 1, /) -> None:
        self.total -= done


class TestDefaultScheduler(SchedulerTestBase):
    @pytest.fixture
    @override
    def sut(self) -> Scheduler:
        return DefaultScheduler(ui=NoOpUi())

    async def test_progress(self) -> None:
        progress = _Progress()
        async with DefaultScheduler(
            context=Context(progress=progress), ui=NoOpUi()
        ) as sut:
            await sut.add(NoOpJob("job"))
            assert progress.total == 1
            batch = await sut.get()
            await batch()
            assert progress.total == 0
