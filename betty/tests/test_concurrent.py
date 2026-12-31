__lazy_modules__ = {
    "asyncio",
    "collections.abc",
    "pytest_mock",
    "threading",
    "unittest.mock",
}

import asyncio
import threading
import time
from asyncio import create_task, gather, sleep, wait_for
from collections.abc import Sequence
from typing import Final, override
from unittest.mock import call

import pytest
from pytest_mock import MockerFixture

from betty.concurrent import Ledger, Lock, RateLimiter, ThreadSafeLock, backoff
from betty.test.coverage import covers


class _LockTestDummyLock(Lock):
    def __init__(self, acquire: bool):
        self._acquire = acquire

    @override
    async def acquire(self, *, wait: bool = True) -> bool:
        if self._acquire:
            return True
        await sleep(999999999)
        return False  # pragma: nocover

    @override
    async def release(self) -> None:
        pass


class TestLock:
    @covers(Lock.__aexit__)
    async def test___aenter____and___aexit___with_acquisition(self) -> None:
        async with _LockTestDummyLock(True):
            pass

    @covers(Lock.__aexit__)
    async def test___aenter____and___aexit___without_acquisition(self) -> None:
        sut = _LockTestDummyLock(False)
        with pytest.raises(asyncio.TimeoutError):
            await wait_for(sut.__aenter__(), 0.000000001)


class TestThreadSafeLock:
    @covers(ThreadSafeLock.release)
    async def test_acquire__should_acquire_immediately(self) -> None:
        lock = threading.Lock()
        sut = ThreadSafeLock(lock)
        assert await sut.acquire()
        assert lock.locked()
        await sut.release()
        assert not lock.locked()

    async def test_acquire__should_acquire_after_waiting(self) -> None:
        lock = threading.Lock()
        sut = ThreadSafeLock(lock)
        lock.acquire()
        task = create_task(sut.acquire())
        await sleep(1)
        lock.release()
        assert await task

    async def test_acquire__should_not_acquire_if_not_waiting(self) -> None:
        lock = threading.Lock()
        sut = ThreadSafeLock(lock)
        lock.acquire()
        assert not await sut.acquire(wait=False)
        lock.release()

    def test_lock(self) -> None:
        lock = threading.Lock()
        assert ThreadSafeLock(lock).lock is lock


class TestRateLimiter:
    _test_wait_parameters: Final[Sequence[tuple[int, int, int]]] = [
        (0, 100, 100),
        # This is one higher than the rate limiter's maximum, to ensure we spend at least one full period.
        (1, 101, 100),
    ]

    @pytest.mark.parametrize(
        ("expected", "consumers", "maximum"),
        _test_wait_parameters,
    )
    @covers(RateLimiter.__aenter__, RateLimiter.__aexit__)
    async def test_wait(self, expected: int, consumers: int, maximum: int) -> None:
        sut = RateLimiter(maximum)

        async def _task() -> None:
            async with sut:
                pass

        start = time.time()
        await gather(*(_task() for _ in range(consumers)))
        end = time.time()
        duration = end - start
        assert duration >= expected

    async def test_is_available(self) -> None:
        sut = RateLimiter(1, 1)

        await sut.wait()
        assert not await sut.is_available()
        await sleep(2)
        assert await sut.is_available()


class TestLedger:
    async def test_ledger__with_wait_with_unlocked(self) -> None:
        transaction_id = "my-first-transaction-id"
        sut = Ledger(ThreadSafeLock())
        lock = sut.ledger(transaction_id)
        assert await lock.acquire()
        await lock.release()

    async def test_ledger__without_wait_with_unlocked(self) -> None:
        transaction_id = "my-first-transaction-id"
        sut = Ledger(ThreadSafeLock())
        lock = sut.ledger(transaction_id)
        assert await lock.acquire(wait=False)
        await lock.release()

    async def test_ledger__with_wait_with_locked(self) -> None:
        transaction_id = "my-first-transaction-id"
        sut = Ledger(ThreadSafeLock())
        lock = sut.ledger(transaction_id)
        await lock.acquire()
        task = create_task(lock.acquire())
        await sleep(1)
        await lock.release()
        assert await task

    async def test_ledger__without_wait_with_locked(self) -> None:
        transaction_id = "my-first-transaction-id"
        sut = Ledger(ThreadSafeLock())
        lock = sut.ledger(transaction_id)
        await lock.acquire()
        assert not await lock.acquire(wait=False)
        await lock.release()


async def test_backoff(mocker: MockerFixture) -> None:
    m_sleep = mocker.patch("asyncio.sleep")
    async for iteration in backoff():
        if iteration == 9:
            break

    assert m_sleep.call_count == 9
    m_sleep.assert_has_awaits([
        call(0.001),
        call(0.002),
        call(0.004),
        call(0.008),
        call(0.016),
        call(0.032),
        call(0.064),
        call(0.128),
        call(0.128),
    ])
