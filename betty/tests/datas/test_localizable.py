__lazy_modules__ = {
    "betty.datas.localizable",
    "betty.exception",
    "betty.locale",
    "betty.localizables.markup",
    "betty.localizables.static",
    "betty.localized",
    "betty.localizer",
    "betty.portable.error",
    "betty.typing",
    "pytest",
}

from typing import override

import pytest

from betty.datas.localizable import (
    CountableLocalizableDefinition,
    LocalizableDefinition,
)
from betty.exception import HumanFacingException
from betty.locale import default_locale, default_locale_tag
from betty.localizable import CountableLocalizable, Localizable, LocalizableCount
from betty.localizables.markup import Paragraph
from betty.localizables.static import (
    CountableStaticTranslations,
    InvalidPluralTag,
    MissingPluralTag,
    ResolvableStaticTranslations,
    StaticTranslations,
)
from betty.localized import LocalizedStr
from betty.localizer import default_localizer
from betty.portable.error import NotDumpable
from betty.typing import Unreachable


class TestLocalizableDefinition:
    def test_load__without_translations_should_error(self) -> None:
        with pytest.raises(HumanFacingException):
            LocalizableDefinition().porter.load({})

    def test_load__with_string(self) -> None:
        assert (
            default_localizer.localize(
                LocalizableDefinition().porter.load("Hello, world!")
            )
            == "Hello, world!"
        )

    def test_load__with_mapping_minimal_without_locale(self) -> None:
        loaded = LocalizableDefinition().porter.load({
            "": "Hello, world, but in an unknown language!",
        })
        assert isinstance(loaded, LocalizedStr)
        assert loaded == "Hello, world, but in an unknown language!"

    def test_load__with_mapping_minimal_with_locale(self) -> None:
        loaded = LocalizableDefinition().porter.load({
            default_locale_tag: "Hello, world!",
        })
        assert isinstance(loaded, LocalizedStr)
        assert loaded == "Hello, world!"

    def test_load__with_mapping_full(self) -> None:
        loaded = LocalizableDefinition().porter.load({
            default_locale_tag: "Hello, world!",
            "": "Hello, world, but in an unknown language!",
        })
        assert isinstance(loaded, StaticTranslations)
        assert loaded.translations == {
            default_locale: "Hello, world!",
            None: "Hello, world, but in an unknown language!",
        }

    def test_dump__with_static_translations_single_undetermined(self) -> None:
        localizable = "Hello, world!"
        assert (
            LocalizableDefinition().porter.dump(StaticTranslations(localizable))
            == localizable
        )

    def test_dump__with_static_translations(self) -> None:
        localizable: ResolvableStaticTranslations = {
            default_locale_tag: "Hello, world!",
            "nl-NL": "Hallo, wereld!",
        }

        assert (
            LocalizableDefinition().porter.dump(StaticTranslations(localizable))
            == localizable
        )

    def test_dump__with_unsupported_localizable(self) -> None:
        with pytest.raises(NotDumpable):
            LocalizableDefinition().porter.dump(Paragraph("Hello, world!"))


class _NotDumpableCountableLocalizable(CountableLocalizable):
    @override
    def count(self, count: LocalizableCount, /) -> Localizable:
        raise Unreachable


class TestCountableLocalizableDefinition:
    def test_load_countable_localizable(self) -> None:
        loaded = CountableLocalizableDefinition().porter.load(
            {
                default_locale_tag: {
                    "one": "{count} thing",
                    "other": "{count} things",
                },
            },
        )
        assert loaded.count(1).localize(default_localizer) == "1 thing"

    def test_load_countable_localizable__without_locales(self) -> None:
        with pytest.raises(HumanFacingException):
            CountableLocalizableDefinition().porter.load({})

    def test_load_countable_localizable__with_missing_plural_tag(self) -> None:
        with pytest.raises(MissingPluralTag):
            CountableLocalizableDefinition().porter.load(
                {
                    default_locale_tag: {},
                },
            )

    def test_load_countable_localizable__wth_invalid_plural_tag(self) -> None:
        with pytest.raises(InvalidPluralTag):
            CountableLocalizableDefinition().porter.load(
                {
                    default_locale_tag: {
                        "one": "{count}",
                        "other": "{count}",
                        "invalid": "{count}",
                    },
                },
            )

    def test_dump_countable_localizable(self) -> None:
        assert CountableLocalizableDefinition().porter.dump(
            CountableStaticTranslations({
                default_locale_tag: {
                    "one": "{count} thing",
                    "other": "{count} things",
                }
            }),
        ) == {
            default_locale_tag: {
                "one": "{count} thing",
                "other": "{count} things",
            }
        }

    def test_dump_countable_localizable__with_unsupported_localizable(self) -> None:
        with pytest.raises(NotDumpable):
            CountableLocalizableDefinition().porter.dump(
                _NotDumpableCountableLocalizable()
            )
