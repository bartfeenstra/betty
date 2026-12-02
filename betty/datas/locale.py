"""
Locale data.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty",
    "betty.assertions.locale",
    "betty.locale",
    "betty.localizables.gettext",
    "betty.localizables.markup",
    "betty.porters.callback",
}

from typing import TYPE_CHECKING, final

from babel import Locale

from betty import samples
from betty.assertions.locale import assert_locale
from betty.data import DataDefinition
from betty.locale import to_language_tag
from betty.localizables.gettext import _
from betty.localizables.markup import Paragraph
from betty.porters.callback import CallbackPorter

if TYPE_CHECKING:
    from betty.localizer import AnyLocalizable


@final
class LocaleDefinition(DataDefinition[Locale]):
    """
    Define a locale (identifier).
    """

    def __init__(
        self,
        label: AnyLocalizable | None = None,
        description: AnyLocalizable | None = None,
    ):
        _description = _(
            "An IETF BCP 47 language tag, such as {example_language_tag}."
        ).format(example_language_tag=samples.language_tag)
        if description:
            _description = Paragraph(description, _description)
        super().__init__(
            label=label or _("Locale"),
            description=_description,
            porter=CallbackPorter[Locale](assert_locale, to_language_tag),
        )
