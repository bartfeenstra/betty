from __future__ import annotations

__lazy_modules__ = {
    "betty.job",
    "betty.job.executor.threading",
    "betty.job.scheduler",
    "betty.uis.no_op",
}

from typing import TYPE_CHECKING, override

import pytest

from betty.job import Job
from betty.job.executor.threading import ThreadPoolExecutor
from betty.job.scheduler import Scheduler
from betty.uis.no_op import NoOpUi

if TYPE_CHECKING:
    from collections.abc import Callable, MutableSet

    from betty.job.executor import Executor


class TestThreadPoolExecutor:
    @pytest.fixture(
        params=(
            (1, 1),
            (1, 9),
            (9, 1),
            (9, 9),
        )
    )
    async def new_sut(
        self, request: pytest.FixtureRequest
    ) -> Callable[[Scheduler], Executor]:
        return lambda scheduler: ThreadPoolExecutor(
            scheduler,
            async_concurrency=request.param[0],
            threading_concurrency=request.param[1],
        )

    async def test___aexit___with_scheduler_cancelled(
        self, new_sut: Callable[[Scheduler], Executor]
    ) -> None:
        scheduler = Scheduler(ui=NoOpUi())
        async with new_sut(scheduler):
            await scheduler.release()
            await scheduler.cancel(RuntimeError("Oops!"))

    async def test___aexit___with_scheduler_completed(
        self, new_sut: Callable[[Scheduler], Executor]
    ) -> None:
        scheduler = Scheduler(ui=NoOpUi())
        async with new_sut(scheduler), scheduler:
            pass

    async def test___aexit___with_arbitrary_exception(
        self, new_sut: Callable[[Scheduler], Executor]
    ) -> None:
        exception = RuntimeError()
        scheduler = Scheduler(ui=NoOpUi())
        with pytest.raises(type(exception)) as exc_info:
            async with new_sut(scheduler):
                raise exception
        assert exc_info.value is exception

    async def test_start(self, new_sut: Callable[[Scheduler], Executor]) -> None:
        scheduler = Scheduler(ui=NoOpUi())
        sut = new_sut(scheduler)
        await sut.start()
        async with scheduler:
            pass
        await sut.complete()

    async def test_start__when_started(
        self, new_sut: Callable[[Scheduler], Executor]
    ) -> None:
        scheduler = Scheduler(ui=NoOpUi())
        sut = new_sut(scheduler)
        await sut.start()
        await sut.start()
        async with scheduler:
            pass
        await sut.complete()

    @pytest.mark.parametrize(
        "batch_count",
        [
            1,
            999,
        ],
    )
    async def test_complete(
        self, batch_count: int, new_sut: Callable[[Scheduler], Executor]
    ) -> None:
        class _Job(Job):
            def __init__(self, job_id: str, carrier: MutableSet[str], /):
                super().__init__(job_id)
                self._carrier = carrier

            @override
            async def do(self, scheduler: Scheduler, /) -> None:
                self._carrier.add(self.id)

        actual = set()

        scheduler = Scheduler(ui=NoOpUi())
        await scheduler.add(
            *(_Job(str(batch_index), actual) for batch_index in range(batch_count))
        )
        async with new_sut(scheduler), scheduler:
            pass
        assert actual == set(map(str, range(batch_count)))

    async def test_complete__when_not_started(
        self, new_sut: Callable[[Scheduler], Executor]
    ) -> None:
        sut = new_sut(Scheduler(ui=NoOpUi()))
        await sut.complete()

    async def test_complete__when_completed(
        self, new_sut: Callable[[Scheduler], Executor]
    ) -> None:
        scheduler = Scheduler(ui=NoOpUi())
        sut = new_sut(scheduler)
        await sut.start()
        async with scheduler:
            pass
        await sut.complete()
        await sut.complete()

    async def test_cancel__when_started(
        self, new_sut: Callable[[Scheduler], Executor]
    ) -> None:
        scheduler = Scheduler(ui=NoOpUi())
        sut = new_sut(scheduler)
        await sut.start()
        async with scheduler:
            await sut.cancel()

    async def test_cancel__when_not_started(
        self, new_sut: Callable[[Scheduler], Executor]
    ) -> None:
        sut = new_sut(Scheduler(ui=NoOpUi()))
        await sut.cancel()

    async def test_cancel__when_cancelled(
        self, new_sut: Callable[[Scheduler], Executor]
    ) -> None:
        sut = new_sut(Scheduler(ui=NoOpUi()))
        await sut.start()
        await sut.cancel()
        await sut.cancel()
