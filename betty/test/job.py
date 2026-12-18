"""
Test utilities for :py:mod:`betty.job`.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.job.executor.asyncio",
    "betty.job.scheduler",
    "betty.uis.no_op",
}

from typing import TYPE_CHECKING

from betty.job.executor.asyncio import AsyncExecutor
from betty.job.scheduler import Scheduler
from betty.uis.no_op import NoOpUi

if TYPE_CHECKING:
    from betty.job import Job


async def do(*jobs: Job) -> None:
    """
    Do a number of jobs.
    """
    scheduler = Scheduler(ui=NoOpUi())
    async with AsyncExecutor(scheduler):
        await scheduler.add(*jobs)
        async with scheduler:
            pass
