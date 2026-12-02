"""
The ``build_content`` Jinja filter.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.content_builder", "betty.jinja", "markupsafe"}

from typing import TYPE_CHECKING, Self, final, override

from jinja2 import pass_context
from markupsafe import Markup

from betty.content_builder import ContentBuilder, build
from betty.factory import Factory, Manufacturable
from betty.jinja import context_document
from betty.jinja.filter import JinjaFilter, JinjaFilterDefinition
from betty.project import Project

if TYPE_CHECKING:
    from collections.abc import Iterable

    from jinja2.runtime import Context


@final
@JinjaFilterDefinition("build-content", auto=True)
class BuildContent(JinjaFilter, Manufacturable):
    """
    Build content from content configuration.

    .. plugin:: jinja-filter:build-content
    """

    def __init__(self, *, factory: Factory):
        self._factory = factory

    @override
    @Project.require
    @classmethod
    async def new(cls, project: Project, /) -> Self:
        return cls(factory=project.factory)

    @pass_context
    async def __call__(  # noqa: D102
        self,
        context: Context,
        contents: Iterable[ContentBuilder],
        /,
    ) -> Markup:
        return await build(context_document(context), contents) or Markup("")
