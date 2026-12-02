"""
The Wikipedia summary content plugin.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.associations.has_links",
    "betty.copyright_notice",
    "betty.locale",
    "betty.wiki",
    "betty.wiki.client",
}

from typing import TYPE_CHECKING, Self, final, override

from betty.asset_directories import wiki
from betty.associations.has_links import HasLinks
from betty.content_builder import ContentBuilderDefinition
from betty.content_builders.template import Template, TemplateBuild
from betty.copyright_notice import CopyrightNotice, CopyrightNoticeDefinition
from betty.factory import Manufacturable
from betty.locale import negotiate_locale, resolve_locale
from betty.localizables.gettext import _
from betty.project import Project
from betty.service_providers.wiki import Wiki as WikiExtension
from betty.wiki import NotAPageError, parse_page_url
from betty.wiki.client import Client, ClientError, Summary

if TYPE_CHECKING:
    from collections.abc import Iterable

    from babel import Locale

    from betty.document import Document
    from betty.entities.link import Link
    from betty.jinja import Environment
    from betty.localizer import LocalizerRepository


@final
@ContentBuilderDefinition(
    "wikipedia-summary",
    label=_("Wikipedia summary"),
    requires={
        Project.asset_directories.require(wiki),
        Project.service_providers.require(WikiExtension),
    },
)
class WikipediaSummary(Template, Manufacturable):
    """
    A Wikipedia summary.

    .. plugin:: content-builder:wikipedia-summary
    """

    def __init__(
        self,
        *,
        client: Client,
        copyright_notice: CopyrightNotice,
        jinja: Environment,
        localizers: LocalizerRepository,
    ):
        super().__init__(jinja=jinja)
        self._client = client
        self._copyright_notice = copyright_notice
        self._localizers = localizers

    @override
    @Project.require
    @classmethod
    async def new(cls, project: Project, /) -> Self:
        return cls(
            client=await (await project.service_providers[WikiExtension]).client,
            jinja=await project.jinja,
            localizers=project.localizers,
            copyright_notice=await project.factory.new(
                (
                    await project.plugins[CopyrightNoticeDefinition][
                        "wikipedia-contributors"
                    ]
                ).cls
            ),
        )

    @override
    async def build_template(self, document: Document) -> TemplateBuild:
        if isinstance(document.resource, HasLinks):
            summary = await self._get_summary(
                document.localizer.locale, document.resource.links
            )
            if summary:
                return "component/wiki/wikipedia-summary.html.j2", {
                    "wikipedia_summary": summary,
                    "wikipedia_summary_copyright_notice": self._copyright_notice,
                }
        return None

    async def _get_summary(
        self, locale: Locale, links: Iterable[Link]
    ) -> Summary | None:
        localizer = await self._localizers.get(locale)
        for link in links:
            try:
                page_language, page_name = parse_page_url(localizer.localize(link.url))
            except NotAPageError:
                continue
            if (
                negotiate_locale(
                    locale, list(filter(None, [resolve_locale(page_language)]))
                )
                is None
            ):
                continue
            try:
                return await self._client.get_summary(page_language, page_name)
            except ClientError:
                continue
        return None
