from __future__ import annotations

__lazy_modules__ = {
    "asyncio",
    "betty.job.executor.asyncio",
    "betty.job.scheduler",
    "betty.jobs.no_op",
    "betty.jobs.raise_exception",
    "betty.jobs.sleep",
    "betty.uis.no_op",
}

from asyncio import create_task
from typing import TYPE_CHECKING, override

import pytest

from betty.job import Context, Job
from betty.job.executor.asyncio import AsyncExecutor
from betty.job.scheduler import (
    Cancelled,
    Completed,
    CyclicDependencyError,
    DuplicateJobError,
    Released,
    Scheduler,
    UnknownJobError,
)
from betty.jobs.no_op import NoOpJob
from betty.jobs.raise_exception import RaiseException
from betty.jobs.sleep import Sleep
from betty.progress import Progress
from betty.uis.no_op import NoOpUi

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, MutableSequence, Sequence


class TestCyclicDependencyError:
    def test_new(self) -> None:
        sut = CyclicDependencyError(["my-first-job", "my-second-job", "my-first-job"])
        assert (
            str(sut)
            == 'Job "my-first-job" has cyclic dependencies: "my-first-job" -> "my-second-job" -> "my-first-job".'
        )


class TestDuplicateJobError:
    def test_new(self) -> None:
        sut = DuplicateJobError("my-first-job")
        assert (
            str(sut)
            == 'Job "my-first-job" was added already, and cannot be added again.'
        )


class TestUnknownJobError:
    def test_new(self) -> None:
        sut = UnknownJobError("my-first-job")
        assert str(sut) == 'Job "my-first-job" was never added.'


class _Progress(Progress):
    def __init__(self):
        self.total = 0

    @override
    async def add(self, add: int = 1, /) -> None:
        self.total += add

    @override
    async def done(self, done: int = 1, /) -> None:
        self.total -= done


class _Job(Job):
    def __init__(
        self,
        job_id: str,
        carrier: MutableSequence[_Job] | None = None,
        /,
        *,
        additional_jobs: Sequence[Callable[[MutableSequence[_Job]], _Job]]
        | None = None,
        dependencies: Iterable[str] = (),
        dependents: Iterable[str] = (),
        priority: bool = False,
    ):
        super().__init__(
            job_id, dependencies=dependencies, dependents=dependents, priority=priority
        )
        self.carrier = [] if carrier is None else carrier
        self._additional_jobs = additional_jobs

    @override
    async def do(self, scheduler: Scheduler, /) -> None:
        if self._additional_jobs is not None:
            for additional_job in self._additional_jobs:
                await scheduler.add(additional_job(self.carrier))
        if self.carrier is not None:
            self.carrier.append(self)


class TestScheduler:
    @pytest.fixture
    def sut(self) -> Scheduler:
        return Scheduler(ui=NoOpUi())

    async def test_progress(self) -> None:
        progress = _Progress()
        async with Scheduler(context=Context(progress=progress), ui=NoOpUi()) as sut:
            await sut.add(NoOpJob("job"))
            assert progress.total == 1
            batch = await sut.get()
            await batch()
            assert progress.total == 0

    async def test___aexit____with_exception(self, sut: Scheduler) -> None:
        exception = RuntimeError()
        with pytest.raises(type(exception)) as exc_info:
            async with sut:
                raise exception
        assert exc_info.value is exception

    async def test_add(self, sut: Scheduler) -> None:
        await sut.add(_Job("job"))

    async def test_add__with_duplicate_job(self, sut: Scheduler) -> None:
        await sut.add(_Job("job"))
        with pytest.raises(DuplicateJobError):
            await sut.add(_Job("job"))

    async def test_add__with_dependent_post_release(self, sut: Scheduler) -> None:
        await sut.release()
        with pytest.raises(Released):
            await sut.add(
                _Job("dependent"), _Job("dependency", dependents={"dependent"})
            )

    async def test_release(self, sut: Scheduler) -> None:
        await sut.release()
        await sut.complete()

    @pytest.mark.parametrize(
        ("expected", "pre_release_jobs", "post_release_jobs"),
        [
            # No jobs.
            ([], [], []),
            # Isolated jobs.
            (
                ["isolated"],
                [],
                [
                    lambda carrier: _Job("isolated", carrier),
                ],
            ),
            (
                {f"isolated:{index}" for index in range(999)},
                [],
                [
                    lambda carrier, index=index: _Job(f"isolated:{index}", carrier)
                    for index in range(999)
                ],
            ),
            # A simple dependency, provided in different orders.
            (
                ["dependency", "dependent"],
                [],
                [
                    lambda carrier: _Job("dependency", carrier),
                    lambda carrier: _Job(
                        "dependent", carrier, dependencies={"dependency"}
                    ),
                ],
            ),
            (
                ["dependency", "dependent"],
                [],
                [
                    lambda carrier: _Job(
                        "dependent", carrier, dependencies={"dependency"}
                    ),
                    lambda carrier: _Job("dependency", carrier),
                ],
            ),
            # A simple dependent.
            (
                ["dependency", "dependent"],
                [
                    lambda carrier: _Job(
                        "dependency", carrier, dependents={"dependent"}
                    ),
                ],
                [
                    lambda carrier: _Job("dependent", carrier),
                ],
            ),
            # One job adding another, isolated job
            (
                ["one", "other"],
                [],
                [
                    lambda carrier: _Job(
                        "one",
                        carrier,
                        additional_jobs=[lambda carrier: _Job("other", carrier)],
                    )
                ],
            ),
            # Diamond-shaped dependencies.
            (
                {"one", "two-one", "two-two", "three"},
                [],
                [
                    lambda carrier: _Job("one", carrier),
                    lambda carrier: _Job("two-one", carrier, dependencies={"one"}),
                    lambda carrier: _Job("two-two", carrier, dependencies={"one"}),
                    lambda carrier: _Job(
                        "three", carrier, dependencies={"two-one", "two-two"}
                    ),
                ],
            ),
            # One job adding another job as a dependent by being its dependency.
            (
                ["dependency", "dependent"],
                [],
                [
                    lambda carrier: _Job(
                        "dependency",
                        carrier,
                        additional_jobs=[
                            lambda carrier: _Job(
                                "dependent", carrier, dependencies={"dependency"}
                            )
                        ],
                    )
                ],
            ),
            # Multiple jobs that must be run in a different order due to durations.
            (
                ["priority", "no-priority"],
                [],
                [
                    lambda carrier: _Job("no-priority", carrier, priority=False),
                    lambda carrier: _Job("priority", carrier, priority=True),
                ],
            ),
        ],
    )
    async def test_get__returns_job(
        self,
        expected: set[str] | Sequence[str],
        pre_release_jobs: Sequence[Callable[[MutableSequence[_Job]], _Job]],
        post_release_jobs: Sequence[Callable[[MutableSequence[_Job]], _Job]],
        sut: Scheduler,
    ) -> None:
        carrier = []
        async with AsyncExecutor(sut):
            await sut.add(*(job(carrier) for job in pre_release_jobs))
            await sut.release()
            await sut.add(*(job(carrier) for job in post_release_jobs))
            await sut.complete()

        actual_ids = (job.id for job in carrier)
        actual = set(actual_ids) if isinstance(expected, set) else list(actual_ids)
        assert actual == expected

    async def test_get__raises_when_unknown_dependency(
        self,
        sut: Scheduler,
    ) -> None:
        async with AsyncExecutor(sut):
            await sut.add(_Job("dependent", dependencies={"dependency"}))
            with pytest.raises(UnknownJobError):
                async with sut:
                    pass

    async def test_get__raises_when_cyclic(self, sut: Scheduler) -> None:
        await sut.add(_Job("one", dependencies={"other"}))
        await sut.add(_Job("other", dependencies={"one"}))
        with pytest.raises(CyclicDependencyError):
            async with sut:
                await sut.get()

    async def test_get__raises_when_cancelled(self, sut: Scheduler) -> None:
        await sut.cancel()
        with pytest.raises(Cancelled):
            await sut.get()

    async def test_get__raises_when_completed(self, sut: Scheduler) -> None:
        await sut.complete()
        with pytest.raises(Completed):
            await sut.get()

    async def test_get___job_exception_should_cancel(self, sut: Scheduler) -> None:
        reason = RuntimeError()
        await sut.add(RaiseException("", reason))
        with pytest.raises(Cancelled) as exc_info:  # noqa: PT012
            async with sut:
                batch = await sut.get()
                await batch()
        assert exc_info.value.__cause__ is reason

    async def test_get___done_when_cancelled(self, sut: Scheduler) -> None:
        carrier = []
        job = _Job("one", carrier)
        await sut.add(job)
        with pytest.raises(Cancelled):  # noqa: PT012
            async with sut:
                batch = await sut.get()
                await sut.cancel()
                await batch()

        assert carrier == [job]

    async def test___aiter__(self, sut: Scheduler) -> None:
        completion = create_task(sut.complete())
        assert [batch async for batch in sut] == []
        await completion

    async def test_complete__when_completed(self, sut: Scheduler) -> None:
        await sut.complete()
        await sut.complete()

    async def test_complete__when_cancelled(self, sut: Scheduler) -> None:
        await sut.cancel()
        with pytest.raises(Cancelled):
            await sut.complete()

    async def test_cancel(self, sut: Scheduler) -> None:
        await sut.add(Sleep(""))
        await sut.cancel()
        with pytest.raises(Cancelled):
            await sut.get()

    async def test_cancel__with_exception(self, sut: Scheduler) -> None:
        reason = RuntimeError()

        await sut.add(Sleep(""))
        await sut.cancel(reason)
        with pytest.raises(Cancelled) as exc_info:
            await sut.get()
        assert exc_info.value.__cause__ is reason

    async def test_cancel__when_cancelled(self, sut: Scheduler) -> None:
        await sut.cancel()
        await sut.cancel()

    async def test_cancel__when_completed(self, sut: Scheduler) -> None:
        await sut.complete()
        await sut.cancel()

    async def test_context(self, sut: Scheduler) -> None:
        assert sut.context is sut.context
