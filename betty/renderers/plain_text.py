"""
Render plain text to HTML.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.html", "betty.media_types"}

from typing import TYPE_CHECKING, override

from betty.html import plain_text_to_html
from betty.localizables.gettext import _
from betty.media_types import plain_text
from betty.render import Renderer, RendererDefinition

if TYPE_CHECKING:
    from betty.media_type import MediaType


@RendererDefinition("plain-text", label=_("Plain text"))
class PlainText(Renderer):
    """
    .. plugin:: renderer:plain-text.
    """

    @override
    @property
    def media_type(self) -> MediaType:
        return plain_text.media_type

    @override
    async def render(self, content: str, /) -> str:
        return plain_text_to_html(content)
