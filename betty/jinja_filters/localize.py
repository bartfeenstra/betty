"""
The ``localize`` Jinja filter.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.jinja"}

from typing import TYPE_CHECKING, final

from jinja2 import pass_context

from betty.jinja import context_document
from betty.jinja.filter import JinjaFilter, JinjaFilterDefinition

if TYPE_CHECKING:
    from jinja2.runtime import Context

    from betty.localizer import AnyLocalizable


@final
@JinjaFilterDefinition("localize", auto=True)
class Localize(JinjaFilter):
    """
    Localize a value using the context's current localizer.

    .. plugin:: jinja-filter:localize
    """

    @pass_context
    def __call__(  # noqa: D102
        self, context: Context, localizable: AnyLocalizable, /
    ) -> str:
        return context_document(context).localizer.localize(localizable)
