__lazy_modules__ = {
    "aioresponses",
    "betty.app",
    "betty.copyright_notices.wikipedia_contributors",
    "betty.localizer",
    "json",
}

from json import dumps

from aioresponses import aioresponses

from betty.app import App
from betty.copyright_notices.wikipedia_contributors import WikipediaContributors
from betty.localizer import default_localizer


class TestWikipediaContributors:
    async def test_new(self, http_client_mock: aioresponses, isolated_app: App) -> None:
        response_json = {
            "continue": {"llcontinue": "49479|an", "continue": "||"},
            "query": {
                "pages": [
                    {
                        "pageid": 49479,
                        "ns": 4,
                        "title": "Wikipedia:Copyrights",
                        "langlinks": [
                            {"lang": "ab", "title": "Авикипедиа:Автортə зинқәа"},
                            {"lang": "af", "title": "Wikipedia:Kopiereg"},
                            {
                                "lang": "als",
                                "title": "Wikipedia:Urheberrechte beachten",
                            },
                        ],
                    }
                ]
            },
        }
        http_client_mock.get(
            "https://en.wikipedia.org/w/api.php?action=query&titles=Wikipedia:Copyrights&prop=langlinks&lllimit=500&format=json&formatversion=2",
            body=dumps(response_json),
        )
        sut = await WikipediaContributors.new(isolated_app)
        assert default_localizer.localize(sut.url)

    def test_summary(self) -> None:
        assert default_localizer.localize(
            WikipediaContributors("https://example.com").summary
        )

    def test_text(self) -> None:
        assert default_localizer.localize(
            WikipediaContributors("https://example.com").text
        )

    def test_url(self) -> None:
        assert (
            default_localizer.localize(WikipediaContributors("https://example.com").url)
            == "https://example.com"
        )
