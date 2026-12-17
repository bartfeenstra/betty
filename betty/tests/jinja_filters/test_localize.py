__lazy_modules__ = {"betty.localizables.static", "betty.test.conftest"}

from betty.localizables.static import StaticTranslations
from betty.test.conftest import AssertJinja


class TestLocalize:
    async def test___call__(self, assert_jinja_str: AssertJinja) -> None:
        template = "{{ data | localize }}"
        async with assert_jinja_str(
            template, data={"data": StaticTranslations("Hello, world!")}
        ) as rendered:
            assert rendered == "Hello, world!"
