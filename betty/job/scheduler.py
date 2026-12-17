"""
Job scheduling.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.concurrent",
    "betty.job",
    "betty.typing",
    "betty.user",
    "collections",
    "collections.abc",
    "graphlib",
}

from collections import defaultdict
from collections.abc import AsyncGenerator, Iterable
from contextlib import asynccontextmanager
from graphlib import CycleError, TopologicalSorter
from typing import TYPE_CHECKING, Final, Self, cast, final

from typing_extensions import sentinel

from betty.concurrent import ThreadSafeLock, backoff
from betty.job import Context, Job
from betty.typing import Unreachable
from betty.user import Severity

if TYPE_CHECKING:
    from collections.abc import (
        AsyncIterator,
        Awaitable,
        Callable,
        MutableMapping,
        MutableSequence,
        Sequence,
    )
    from types import TracebackType

    from betty.user.ui import Ui

type ScheduledJobBatch = Callable[[], Awaitable[None]]
"""
A callable to call one or more jobs.

The callable MUST cancel the scheduler if an error is raised.
"""


class Closed(Exception):
    """
    Raised when a scheduler is closed.
    """


class Cancelled(Closed):
    """
    Raised when a scheduler has cancelled.
    """


class Released(Exception):
    """
    Raised when a scheduler has been released.
    """


@final
class CyclicDependencyError(Cancelled):
    """
    Raised when a scheduler has cancelled due to a cyclic dependency.
    """

    def __init__(self, job_ids: Sequence[str], /):
        assert job_ids
        cycle = " -> ".join(f'"{job_id}"' for job_id in job_ids)
        super().__init__(f'Job "{job_ids[0]}" has cyclic dependencies: {cycle}.')


@final
class UnknownJobError(Cancelled):
    """
    Raised when a scheduler has cancelled due to an unknown job.
    """

    def __init__(self, job_id: str, /):
        super().__init__(f'Job "{job_id}" was never added.')


@final
class DuplicateJobError(Cancelled):
    """
    Raised when a scheduler cannot add the same job (ID) more than once.
    """

    def __init__(self, job_id: str, /):
        super().__init__(
            f'Job "{job_id}" was added already, and cannot be added again.'
        )


@final
class Completed(Closed):
    """
    Raised when a scheduler has completed.
    """


@final
class _ScheduledJobBatch:
    def __init__(
        self,
        scheduler: Scheduler,
        ui: Ui,
        done: Callable[[Sequence[str]], Awaitable[None]],
        jobs: Sequence[Job],
        /,
    ):
        self._scheduler = scheduler
        self._ui = ui
        self._done = done
        self._jobs = jobs

    async def __call__(self) -> None:
        try:
            for job in self._jobs:
                await self._ui.message(f'Doing job "{job.id}"…', Severity.DEBUG)
                await job.do(self._scheduler)
        except BaseException as reason:
            await self._scheduler.cancel(reason)
            return
        await self._done([job.id for job in self._jobs])


_UnknownJob = sentinel("_UnknownJob")


@final
class Scheduler:
    """
    The job scheduler.
    """

    def __init__(self, *, ui: Ui, context: Context | None = None):
        self.context: Final[Context] = Context() if context is None else context
        """
        The context for all jobs in this scheduler.
        """
        self._ui = ui
        self._lock = ThreadSafeLock()
        self._released = False
        self._cancelled = False
        self._cancelled_reason: BaseException | None = None
        self._completed = False
        self._jobs: MutableMapping[str, Job | _UnknownJob] = defaultdict(
            lambda: _UnknownJob
        )
        self._job_dependencies: MutableMapping[str, set[str]] = defaultdict(set)
        self._scheduled_jobs: set[str] = set()
        self._releasable_jobs_queue: MutableSequence[str] = []
        self._releasable_jobs_sorter: TopologicalSorter[str] | None = None
        self._released_jobs: set[str] = set()
        self._done_jobs: set[str] = set()

    def _is_open(self) -> bool:
        return not self._cancelled and not self._completed

    def _assert_open(self) -> None:
        self._assert_not_cancelled()
        self._assert_not_completed()

    def _assert_not_cancelled(self) -> None:
        if self._cancelled:
            if isinstance(self._cancelled_reason, Cancelled):
                raise self._cancelled_reason
            raise Cancelled from self._cancelled_reason

    def _assert_not_completed(self) -> None:
        if self._completed:
            raise Completed

    async def add(self, *jobs: Job) -> None:
        """
        Add a new job.
        """
        async with self._lock:
            self._assert_open()
            self._releasable_jobs_sorter = None
            for job in jobs:
                if self._jobs[job.id] is not _UnknownJob:
                    raise DuplicateJobError(job.id)
                if job.dependents:
                    if self._released:
                        raise Released
                    for dependent in job.dependents:
                        self._job_dependencies[dependent].add(job.id)
                self._jobs[job.id] = job
                self._scheduled_jobs.add(job.id)
                self._job_dependencies[job.id].update(
                    job.dependencies - self._done_jobs
                )
            await self.context.progress.add(len(jobs))

    async def release(self) -> None:
        """
        Release the scheduler.

        Once called, jobs are released by :py:meth:`betty.job.scheduler.Scheduler.get`, and
        new jobs with dependents can no longer be added.
        """
        async with self._lock:
            self._released = True

    def _update_releasable_jobs(self) -> None:
        if self._releasable_jobs_sorter is None:
            self._releasable_jobs_sorter = TopologicalSorter(self._job_dependencies)
            try:
                self._releasable_jobs_sorter.prepare()
            except CycleError as error:
                raise CyclicDependencyError(error.args[1]) from None

        possibly_newly_releasable_job_ids = self._releasable_jobs_sorter.get_ready()
        if possibly_newly_releasable_job_ids:
            newly_releasable_job_ids = set()
            unknown_job_id: str | None = None
            for possibly_newly_releasable_job_id in possibly_newly_releasable_job_ids:
                # A job may have been marked done since the last update.
                if possibly_newly_releasable_job_id in self._done_jobs:
                    self._releasable_jobs_sorter.done(possibly_newly_releasable_job_id)
                # Ignore jobs that have been issued already.
                elif possibly_newly_releasable_job_id in self._released_jobs:
                    continue
                else:
                    possibly_newly_releasable_job = self._jobs[
                        possibly_newly_releasable_job_id
                    ]
                    if possibly_newly_releasable_job is _UnknownJob:
                        unknown_job_id = possibly_newly_releasable_job_id
                        continue
                    self._scheduled_jobs.discard(possibly_newly_releasable_job_id)
                    newly_releasable_job_ids.add(possibly_newly_releasable_job_id)
            self._releasable_jobs_queue = [
                job.id
                for job in sorted(
                    cast(
                        Iterable[Job],
                        (
                            self._jobs[job_id]
                            for job_id in {
                                *self._releasable_jobs_queue,
                                *newly_releasable_job_ids,
                            }
                            if self._jobs[job_id] is not _UnknownJob
                        ),
                    ),
                    key=lambda job: job.priority,
                    reverse=True,
                )
            ]
            if (
                not self._releasable_jobs_queue
                and not self._released_jobs
                and unknown_job_id is not None
            ):
                raise UnknownJobError(unknown_job_id)

    async def get(self) -> ScheduledJobBatch:
        """
        Get a batch of jobs to execute.
        """
        async with self._cancel_on_exception():
            async for _ in backoff():
                async with self._lock:
                    batch = await self._get()
                    if batch is not None:
                        return batch
        raise Unreachable

    async def __anext__(self) -> ScheduledJobBatch:
        try:
            return await self.get()
        except Completed:
            raise StopAsyncIteration from None

    def __aiter__(self) -> AsyncIterator[ScheduledJobBatch]:
        return self

    async def _get(self) -> ScheduledJobBatch | None:
        self._assert_open()
        if not self._released:
            return None
        self._update_releasable_jobs()

        jobs: MutableSequence[Job] = []
        index = 0
        releasable_job_count = len(self._releasable_jobs_queue)
        while len(jobs) <= 9 and index < releasable_job_count:
            releasable_job = self._jobs[self._releasable_jobs_queue[index]]
            assert isinstance(releasable_job, Job)
            if jobs and (jobs[0].priority or releasable_job.priority):
                break
            self._releasable_jobs_queue.pop(index)
            releasable_job_count -= 1
            self._released_jobs.add(releasable_job.id)
            jobs.append(releasable_job)
        if jobs:
            return _ScheduledJobBatch(self, self._ui, self._done, jobs)
        return None

    async def _done(self, job_ids: Sequence[str], /) -> None:
        async with self._cancel_on_exception():
            async with self._lock:
                for job_id in job_ids:
                    if self._releasable_jobs_sorter is not None:
                        self._releasable_jobs_sorter.done(job_id)
                    self._released_jobs.remove(job_id)
                    self._done_jobs.add(job_id)
                    self._job_dependencies.pop(job_id)
                    for job_dependencies in self._job_dependencies.values():
                        job_dependencies.discard(job_id)
            await self.context.progress.done(len(job_ids))

    @asynccontextmanager
    async def _cancel_on_exception(self) -> AsyncGenerator[None]:
        try:
            yield
        except BaseException as exception:
            await self.cancel(exception)
            raise

    async def cancel(self, reason: BaseException | None = None, /) -> None:
        """
        Close the scheduler and cancel any pending jobs.
        """
        async with self._lock:
            if not self._is_open():
                return
            self._assert_open()
            self._cancelled = True
            self._cancelled_reason = reason

    async def complete(self) -> None:
        """
        Close the scheduler and wait for any pending jobs to complete.
        """
        async with self._cancel_on_exception():
            async for _ in backoff():
                async with self._lock:
                    if self._completed:
                        return
                    self._assert_not_cancelled()
                    if (
                        not self._scheduled_jobs
                        and not self._releasable_jobs_queue
                        and not self._released_jobs
                    ):
                        self._completed = True
                        return

    async def __aenter__(self) -> Self:
        await self.release()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if exc_val is None:
            await self.complete()
        else:
            await self.cancel(exc_val)
