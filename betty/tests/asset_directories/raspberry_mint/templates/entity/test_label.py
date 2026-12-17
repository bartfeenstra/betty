from __future__ import annotations

__lazy_modules__ = {"betty.localizer", "betty.test_utils.entity"}

from typing import TYPE_CHECKING

from betty.localizer import default_localizer
from betty.test_utils.entity import DummyEntityOne

if TYPE_CHECKING:
    from betty.test_utils.conftest import AssertJinja


async def test_minimal(assert_raspberry_mint_jinja_file: AssertJinja) -> None:
    entity = DummyEntityOne()
    expected = (
        f'<span lang="und" dir="auto">{default_localizer.localize(entity.label)}</span>'
    )
    async with assert_raspberry_mint_jinja_file(
        "entity/label.html.j2", data={"entity": entity}
    ) as rendered:
        assert rendered == expected


async def test_with_persistent_id(
    assert_raspberry_mint_jinja_file: AssertJinja,
) -> None:
    entity = DummyEntityOne(id="my-first-entity")
    expected = f'<a href="/dummy-one/{entity.id}/index.html"><span lang="und" dir="auto">Dummy (one) my-first-entity</span></a>'
    async with assert_raspberry_mint_jinja_file(
        "entity/label.html.j2", data={"entity": entity}
    ) as rendered:
        assert rendered == expected


async def test_embedded(assert_raspberry_mint_jinja_file: AssertJinja) -> None:
    entity = DummyEntityOne(id="my-first-entity")
    expected = '<span lang="und" dir="auto">Dummy (one) my-first-entity</span>'
    async with assert_raspberry_mint_jinja_file(
        "entity/label.html.j2", data={"entity": entity, "embedded": True}
    ) as rendered:
        assert rendered == expected
