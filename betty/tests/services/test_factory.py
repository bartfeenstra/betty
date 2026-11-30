from __future__ import annotations

from betty.services.factory import HasFactory


class TestHasFactory:
    async def test_factory(self) -> None:
        class _TargetType:
            pass

        sut = HasFactory()
        assert isinstance(await sut.factory.new(_TargetType), _TargetType)
