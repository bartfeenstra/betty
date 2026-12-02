"""
Provide the Locale API.
"""

from __future__ import annotations

__lazy_modules__ = {"babel.core", "contextlib"}

from contextlib import suppress
from functools import lru_cache
from typing import TYPE_CHECKING, Final

from babel import Locale
from babel.core import UnknownLocaleError

import betty.dirs

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence
    from pathlib import Path

    from betty.localized import Localized

_locale_directory: Final[Path] = betty.dirs.builtin_asset_directory / "locale"


default_locale: Final[Locale] = Locale("en", "US")
"""
Betty's default locale (US English).
"""

default_locale_tag: Final[str] = "en-US"
"""
The `IETF BCP 47 <https://tools.ietf.org/html/bcp47>`_ language tag for Betty's default locale (US English).
"""


type ResolvableLocale = Locale | str
"""
A locale or a locale identifier.
"""


def resolve_locale(locale: ResolvableLocale, /) -> Locale:
    """
    Ensure that the given value is a locale.

    :raises betty.locale.InvalidLocale: Raised if the given identifier is not a valid locale.
    :raises betty.locale.LocaleNotFoundError: Raised if the given locale cannot be found.
    """
    if isinstance(locale, Locale):
        return locale
    return from_language_tag(locale)


def to_language_tag(locale: Locale | None, /) -> str:
    """
    Formats a locale as an `IETF BCP 47 <https://tools.ietf.org/html/bcp47>`_ language tag.
    """
    if locale is None:
        return "und"
    return "-".join(
        part
        for part in [
            locale.language,
            locale.script,
            locale.territory,
        ]
        if part
    )


def from_language_tag(language_tag: str, /) -> Locale:
    """
    Get a locale from its `IETF BCP 47 <https://tools.ietf.org/html/bcp47>`_ language tag.

    :raises betty.locale.InvalidLocale: Raised if the given identifier is not a valid locale.
    :raises betty.locale.LocaleNotFoundError: Raised if the given locale cannot be found.
    """
    locale = _from_language_tag(language_tag)
    if isinstance(locale, Locale):
        return locale
    raise locale


@lru_cache
def _from_language_tag(locale: str, /) -> Locale | Exception:
    try:
        return Locale.parse(locale, sep="-")
    except ValueError:
        from betty.locale.error import InvalidLocale

        return InvalidLocale(locale)
    except UnknownLocaleError:
        from betty.locale.error import UnknownLocale

        return UnknownLocale(locale)


def negotiate_locale(
    preferred_locales: Locale | Iterable[Locale], available_locales: Iterable[Locale], /
) -> Locale | None:
    """
    Negotiate the preferred locale from an iterable.
    """
    return _negotiate_locale(
        (preferred_locales,)
        if isinstance(preferred_locales, Locale)
        else tuple(preferred_locales),
        tuple(available_locales),
    )


@lru_cache
def _negotiate_locale(
    preferred_locales: tuple[Locale, ...], available_locales: tuple[Locale, ...], /
) -> Locale | None:
    preferred_locale_babel_identifiers = list(map(str, preferred_locales))
    available_locale_babel_identifiers = list(map(str, available_locales))
    negotiated_locale = Locale.negotiate(
        preferred_locale_babel_identifiers, available_locale_babel_identifiers
    )
    if negotiated_locale is not None:
        return negotiated_locale
    return Locale.negotiate(
        [
            (
                babel_identifier.split("_")[0]
                if "_" in babel_identifier
                else babel_identifier
            )
            for babel_identifier in preferred_locale_babel_identifiers
        ],
        available_locale_babel_identifiers,
    )


def plural_tags(locale: Locale) -> Sequence[str]:
    """
    Get a locale's plural tags.
    """
    tags = list(locale.plural_form.tags)
    if "other" not in tags:
        tags.append("other")
    return tags


def negotiate_has_locales(
    preferred_locales: Locale | Sequence[Locale],
    has_locales: Sequence[Localized],
) -> Localized | None:
    """
    Negotiate the preferred value from a sequence.
    """
    negotiated_locale = negotiate_locale(
        preferred_locales,
        [
            has_locale.locale
            for has_locale in has_locales
            if has_locale.locale is not None
        ],
    )
    if negotiated_locale is not None:
        for has_locale in has_locales:
            if has_locale.locale == negotiated_locale:
                return has_locale
    for has_locale in has_locales:
        if has_locale.locale is None:
            return has_locale
    with suppress(IndexError):
        return has_locales[0]
    return None
