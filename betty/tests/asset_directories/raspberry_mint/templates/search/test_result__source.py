__lazy_modules__ = {
    "betty.entities.source",
    "betty.localizer",
    "betty.test_utils.conftest",
}

from betty.entities.source import Source
from betty.localizer import default_localizer
from betty.test_utils.conftest import AssertJinja


async def test_minimal(assert_raspberry_mint_jinja_file: AssertJinja) -> None:
    entity = Source()
    async with assert_raspberry_mint_jinja_file(
        "search/result--source.html.j2", data={"entity": entity}
    ) as rendered:
        assert default_localizer.localize(entity.label) in rendered
        assert entity.id in rendered
