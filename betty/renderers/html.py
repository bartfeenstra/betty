"""
Render HTML.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.html.url", "betty.media_types"}

from typing import TYPE_CHECKING, Final, Self, override

from betty.factory import Manufacturable
from betty.html.url import generate_urls
from betty.localizables.gettext import _
from betty.localizables.markup import JoinAnd
from betty.media_types import html
from betty.project import Project
from betty.render import Renderer, RendererDefinition

if TYPE_CHECKING:
    from collections.abc import Sequence

    from betty.media_type import MediaType
    from betty.url_generator import UrlGenerator

_attributes: Final[Sequence[str]] = ("href", "src")


@RendererDefinition(
    "html",
    label="HTML",
    description=_(
        "The values of the following HTML attributes will automatically be replaced with the URLs generated from them where possible: {attributes}"
    ).format(attributes=JoinAnd(*_attributes)),
)
class Html(Manufacturable, Renderer):
    """
    .. plugin:: renderer:html.
    """

    def __init__(self, *, url_generator: UrlGenerator):
        self._url_generator = url_generator

    @override
    @Project.require
    @classmethod
    async def new(cls, project: Project, /) -> Self:
        return cls(url_generator=await project.url_generator)

    @override
    @property
    def media_type(self) -> MediaType:
        return html.media_type

    @override
    async def render(self, content: str, /) -> str:
        return generate_urls(content, _attributes, url_generator=self._url_generator)
