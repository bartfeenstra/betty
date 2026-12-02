"""
URL generators that pass through resources unchanged.
"""

from __future__ import annotations

__lazy_modules__ = {"urllib.parse"}

from typing import TYPE_CHECKING, Any, TypeGuard, final, override
from urllib.parse import urlsplit

from betty.collections.mapping.dict import empty_frozen_dict
from betty.url_generator import UrlGenerator

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from betty.locale import ResolvableLocale
    from betty.media_type import ResolvableMediaType


@final
class PassthroughUrlGenerator(UrlGenerator[str]):
    """
    Returns resources verbatim if they are absolute URLs already.
    """

    @override
    def supports(self, resource: Any, /) -> TypeGuard[str]:
        if not isinstance(resource, str):
            return False
        try:
            return bool(urlsplit(resource).scheme)
        except ValueError:
            return False

    @override
    def generate(
        self,
        resource: str,
        /,
        *,
        absolute: bool = False,
        fragment: str | None = None,
        locale: ResolvableLocale | None = None,
        media_type: ResolvableMediaType | None = None,
        query: Mapping[str, Sequence[str]] = empty_frozen_dict,
    ) -> str:
        return resource
