__lazy_modules__ = {"betty.servers.no_op", "urllib.parse"}

from urllib.parse import urlparse

from betty.servers.no_op import NoOpServer


class TestNoOpServer:
    async def test_start(self) -> None:
        await NoOpServer().start()

    async def test_stop(self) -> None:
        await NoOpServer().stop()

    async def test_public_url(self) -> None:
        sut = NoOpServer()
        assert sut.public_url
        assert any(urlparse(sut.public_url))

    async def test_show(self) -> None:
        await NoOpServer().show()
