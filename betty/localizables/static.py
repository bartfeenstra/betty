"""
Static translations.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.assertions.len",
    "betty.collections.mapping.dict",
    "betty.exception",
    "betty.locale",
    "betty.localizables.gettext",
    "betty.localizables.markup",
    "betty.localized",
    "betty.operator",
}

from typing import TYPE_CHECKING, Final, Self, final, override

from betty.assertions.len import assert_len
from betty.collections.mapping.dict import FrozenDict
from betty.exception import reraise_with_locator
from betty.freezers.frozen import Frozen
from betty.locale import (
    ResolvableLocale,
    negotiate_locale,
    plural_tags,
    resolve_locale,
    to_language_tag,
)
from betty.locale.error import LocaleError
from betty.localizable import CountableLocalizable, Localizable, LocalizableCount
from betty.localizables.gettext import _
from betty.localizables.markup import JoinAnd, Paragraphs, UnorderedList, do_you_mean
from betty.localized import LocalizedStr
from betty.operator import Key

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from babel import Locale

    from betty.localizer import AnyLocalizable, Localizer

type StaticTranslationsMapping = Mapping[Locale | None, str]
"""
Static translations for :py:class:`betty.localizables.static.StaticTranslations`.

Values are a string, or a mapping of locales to translations.

See :py:func:`betty.locale.localizable.assertion.assert_static_translations`.
"""


type ResolvableStaticTranslations = (
    Mapping[ResolvableLocale | None, str] | str | StaticTranslationsMapping
)
"""
Static translations for :py:class:`betty.localizables.static.StaticTranslations`.

Values are a string, or a mapping of locales or language tags to translations.

See :py:func:`betty.locale.localizable.assertion.assert_static_translations`.
"""


type CountableStaticTranslationsMapping = Mapping[Locale, Mapping[str, str]]
"""
Countable static translations for :py:class:`betty.locale.localizable.CountableStaticTranslations`.

Values are mappings of locales to mappings of CLDR plural tags to translations.

See :py:func:`betty.locale.localizable.assertion.assert_countable_static_translations`.
"""


type ResolvableCountableStaticTranslations = Mapping[
    ResolvableLocale, Mapping[str, str]
]
"""
Static translations for :py:class:`betty.localizables.static.StaticTranslations`.

Values are mappings of locales or language tags to mappings of CLDR plural tags to translations.

See :py:func:`betty.locale.localizable.assertion.assert_static_translations`.
"""


@final
class CountableStaticTranslations(Frozen, CountableLocalizable):
    """
    A countable localizable backed by static translations.
    """

    __slots__ = ("translations",)

    def __init__(self, translations: ResolvableCountableStaticTranslations, /):
        assert_len(minimum=1)(translations)
        self.translations: Final[CountableStaticTranslationsMapping] = FrozenDict({
            self._ensure_locale(locale, locale_translations): FrozenDict(
                locale_translations
            )
            for locale, locale_translations in translations.items()
        })
        """
        The translations.
        """

    def _ensure_locale(
        self, locale: ResolvableLocale, translations: Mapping[str, str]
    ) -> Locale:
        locale = resolve_locale(locale)
        with reraise_with_locator(Key(to_language_tag(locale))):
            for plural_tag, translation in translations.items():
                with reraise_with_locator(Key(plural_tag)):
                    assert_len(minimum=1)(translations)
                    if "{count}" not in translation:
                        raise MissingPluralPlaceholder(
                            Paragraphs(
                                _(
                                    "Missing `{{count}}` placeholder in {locale} plural translations"
                                ).format(locale=to_language_tag(locale)),
                                self._format_translations(translations),
                            )
                        )
            provided_plural_tags = set(translations.keys())
            locale_plural_tags = set(plural_tags(locale))
            invalid_plural_tags = provided_plural_tags - locale_plural_tags
            missing_plural_tags = locale_plural_tags - provided_plural_tags
            if invalid_plural_tags:
                raise InvalidPluralTag(
                    Paragraphs(
                        _(
                            "Invalid plural tag(s) {plural_tags} for {locale} translations."
                        ).format(
                            locale=to_language_tag(locale),
                            plural_tags=JoinAnd(
                                *self._format_plural_tags(invalid_plural_tags)
                            ),
                        ),
                        do_you_mean(*self._format_plural_tags(locale_plural_tags)),
                        self._format_translations(translations),
                        self._format_plural_rules_link(locale),
                    )
                )
            if missing_plural_tags:
                raise MissingPluralTag(
                    Paragraphs(
                        _(
                            "Missing plural tag(s) {plural_tags} for {locale} translations."
                        ).format(
                            locale=to_language_tag(locale),
                            plural_tags=JoinAnd(
                                *self._format_plural_tags(missing_plural_tags)
                            ),
                        ),
                        self._format_translations(translations),
                        self._format_plural_rules_link(locale),
                    )
                )
            return locale

    def _format_plural_tags(self, plural_tags: Iterable[str]) -> Iterable[str]:
        return [f'"{plural_tag}"' for plural_tag in sorted(plural_tags)]

    def _format_plural_rules_link(self, locale: Locale) -> AnyLocalizable:
        return _("Read more at {url}").format(
            url=f"https://www.unicode.org/cldr/charts/latest/supplemental/language_plural_rules.html#{locale}"
        )

    def _format_translations(self, translations: Mapping[str, str]) -> AnyLocalizable:
        return UnorderedList(*[
            f"{plural_tag}: {translation}"
            for plural_tag, translation in translations.items()
        ])

    @override
    def count(self, count: LocalizableCount, /) -> Localizable:
        return StaticTranslations({
            locale: self.translations[locale][locale.plural_form(count)]
            for locale in self.translations
        }).format(count=str(count))


@final
class StaticTranslations(Frozen, Localizable):
    """
    A localizable backed by static translations.

    All configuration options
    -------------------------

    This configuration is either a single translation as a string,
    or multiple translations as a key-value mapping.

    A single translation
    ^^^^^^^^^^^^^^^^^^^^

    .. list-table::
       :align: left
       :stub-columns: 1

       * -  Type
         -  string

    A single translation can be set that is to be used for all languages.

    Example configuration:

    .. tab-set::

       .. tab-item:: YAML

          .. code-block:: yaml

              "I am a single translation, used for all languages"

       .. tab-item:: JSON

          .. code-block:: json

              "I am a single translation, used for all languages"

    Multiple translations
    ^^^^^^^^^^^^^^^^^^^^^

    .. list-table::
       :align: left
       :stub-columns: 1

       * -  Type
         -  mapping
                Keys (string) are `IETF BCP 47 language tags <https://en.wikipedia.org/wiki/IETF_language_tag>`_,
                and values (string) are human-readable translations.

    Example configuration:

    .. tab-set::

       .. tab-item:: YAML

          .. code-block:: yaml

              en-US: "I'm the English translation"
              nl-NL: "Ik ben de Nederlandse vertaling"

       .. tab-item:: JSON

          .. code-block:: json

              {
                "en-US": "I'm the English translation",
                "nl-NL": "Ik ben de Nederlandse vertaling",
              }
    """

    __slots__ = ("translations",)

    def __init__(self, translations: ResolvableStaticTranslations, /):
        """
        :param translations: Keys are locales, values are translations.
        """
        super().__init__()
        assert_len(minimum=1)(translations)
        self.translations: Final[StaticTranslationsMapping] = (
            {None: translations}
            if isinstance(translations, str)
            else {
                None if locale is None else resolve_locale(locale): translation
                for locale, translation in translations.items()
            }
        )
        """
        The translations.
        """
        assert len(self.translations) > 0

    @override
    def localize(self, localizer: Localizer, /) -> LocalizedStr:
        if len(self.translations) > 1:
            available_locales = tuple(filter(None, self.translations.keys()))
            negotiated_locale = negotiate_locale(localizer.locale, available_locales)
            if negotiated_locale is not None:
                return LocalizedStr(
                    self.translations[negotiated_locale], locale=negotiated_locale
                )
        locale, translation = next(iter(self.translations.items()))
        return LocalizedStr(translation, locale=locale)

    @classmethod
    def resolve(
        cls, localizable: AnyLocalizable, localizers: Iterable[Localizer], /
    ) -> Self:
        """
        Create a new instance from a :py:class:`betty.localizer.AnyLocalizable`.
        """
        if type(localizable) is cls:
            return localizable  # ty:ignore[invalid-explicit-return]
        return cls({
            localizer.locale: localizer.localize(localizable)
            for localizer in localizers
        })


@final
class MissingPluralPlaceholder(LocaleError):
    """
    Raised when a plural translation is missing a placeholder.
    """


@final
class MissingPluralTag(LocaleError):
    """
    Raised when a countable localizable is missing a plural tag.
    """


@final
class InvalidPluralTag(LocaleError):
    """
    Raised when a countable localizable defines an invalid plural tag.
    """
