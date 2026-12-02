__lazy_modules__ = {
    "betty.entities.person",
    "betty.localizer",
    "betty.test_utils.conftest",
}

from betty.entities.person import Person
from betty.localizer import default_localizer
from betty.test_utils.conftest import AssertJinja


async def test_minimal(assert_raspberry_mint_jinja_file: AssertJinja) -> None:
    entity = Person()
    async with assert_raspberry_mint_jinja_file(
        "search/result--person.html.j2", data={"entity": entity}
    ) as rendered:
        assert default_localizer.localize(entity.label) in rendered
        assert entity.id in rendered
