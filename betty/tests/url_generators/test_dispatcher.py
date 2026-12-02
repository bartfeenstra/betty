__lazy_modules__ = {
    "betty.locale",
    "betty.media_type",
    "betty.url_generators.dispatcher",
    "collections.abc",
}

from collections.abc import Mapping, Sequence
from json import dumps, loads
from typing import Any, TypeGuard, override

import pytest

from betty.collections.mapping.dict import empty_frozen_dict
from betty.locale import ResolvableLocale
from betty.media_type import ResolvableMediaType
from betty.media_types import html, json
from betty.url_generator import UnsupportedResource, UrlGenerator
from betty.url_generators.dispatcher import UrlGeneratorDispatcher


class TestUrlGeneratorDispatcher:
    class _SupportedUrlGenerator(UrlGenerator[Any]):
        @override
        def supports(self, resource: Any, /) -> TypeGuard[Any]:
            return True

        @override
        def generate(
            self,
            resource: Any,
            /,
            *,
            absolute: bool = False,
            fragment: str | None = None,
            locale: ResolvableLocale | None = None,
            media_type: ResolvableMediaType | None = None,
            query: Mapping[str, Sequence[str]] = empty_frozen_dict,
        ) -> str:
            return dumps({
                "resource": resource,
                "media_type": str(media_type),
                "absolute": absolute,
                "locale": locale,
                "fragment": fragment,
                "query": dict(query),
            })

    class _UnsupportedUrlGenerator(UrlGenerator[Any]):
        @override
        def supports(self, resource: Any, /) -> TypeGuard[Any]:
            return False

        @override
        def generate(
            self,
            resource: Any,
            /,
            *,
            absolute: bool = False,
            fragment: str | None = None,
            locale: ResolvableLocale | None = None,
            media_type: ResolvableMediaType | None = None,
            query: Mapping[str, Sequence[str]] = empty_frozen_dict,
        ) -> str:
            raise UnsupportedResource(resource)  # pragma: nocover

    @pytest.mark.parametrize(
        ("expected", "upstreams", "resource"),
        [
            (False, [], "/"),
            (False, [_UnsupportedUrlGenerator()], "/"),
            (True, [_SupportedUrlGenerator()], "/"),
            (
                True,
                [
                    _UnsupportedUrlGenerator(),
                    _SupportedUrlGenerator(),
                ],
                "/",
            ),
        ],
    )
    async def test_supports(
        self, expected: bool, resource: Any, upstreams: Sequence[UrlGenerator]
    ) -> None:
        sut = UrlGeneratorDispatcher(*upstreams)
        assert sut.supports(resource) == expected

    @pytest.mark.parametrize(
        (
            "resource",
            "media_type",
            "absolute",
            "locale",
            "fragment",
            "query",
        ),
        [
            (
                "/",
                html,
                False,
                None,
                None,
                empty_frozen_dict,
            ),
            (
                "/",
                json,
                False,
                None,
                None,
                empty_frozen_dict,
            ),
            (
                "/",
                html,
                True,
                None,
                None,
                empty_frozen_dict,
            ),
            (
                "/",
                html,
                False,
                "nl-NL",
                None,
                empty_frozen_dict,
            ),
            (
                "/",
                html,
                False,
                None,
                "my-first-fragment",
                empty_frozen_dict,
            ),
            (
                "/",
                html,
                False,
                None,
                None,
                {"my_first_query": "my first value"},
            ),
        ],
    )
    async def test_generate(
        self,
        resource: Any,
        media_type: ResolvableMediaType,
        absolute: bool,
        locale: ResolvableLocale | None,
        fragment: str | None,
        query: Mapping[str, Sequence[str]],
    ) -> None:
        sut = UrlGeneratorDispatcher(
            self._UnsupportedUrlGenerator(),
            self._SupportedUrlGenerator(),
        )
        assert loads(
            sut.generate(
                resource,
                absolute=absolute,
                fragment=fragment,
                locale=locale,
                media_type=media_type,
                query=query,
            )
        ) == {
            "resource": resource,
            "media_type": str(media_type),
            "absolute": absolute,
            "locale": locale,
            "fragment": fragment,
            "query": query,
        }
