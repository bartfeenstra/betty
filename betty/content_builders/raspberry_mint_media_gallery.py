"""
The media gallery content plugin.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.associations.has_file_references",
    "betty.service_providers._theme",
}

from typing import TYPE_CHECKING, Self, final, override

from betty.asset_directories import raspberry_mint
from betty.associations.has_file_references import HasFileReferences
from betty.content_builder import ContentBuilderDefinition
from betty.content_builders.template import Template, TemplateBuild
from betty.factory import Manufacturable
from betty.localizables.gettext import _
from betty.project import Project
from betty.service_providers._theme import associated_file_references

if TYPE_CHECKING:
    from betty.document import Document


@final
@ContentBuilderDefinition(
    "raspberry-mint-media-gallery",
    label=_("Media gallery"),
    description=_("Multiple files in a media gallery display"),
    requires={Project.asset_directories.require(raspberry_mint)},
)
class MediaGallery(Template, Manufacturable):
    """
    Multiple files in a media gallery display.

    .. plugin:: content-builder:raspberry-mint-media-gallery
    """

    @override
    @Project.require
    @classmethod
    async def new(cls, project: Project, /) -> Self:
        return cls(jinja=await project.jinja)

    @override
    async def build_template(self, document: Document) -> TemplateBuild:
        if isinstance(document.resource, HasFileReferences):
            return "component/raspberry-mint/media-gallery.html.j2", {
                "file_references": list(associated_file_references(document.resource))
            }
        return None
