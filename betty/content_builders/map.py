"""
The map content plugin.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.entities.event",
    "betty.entities.person",
    "betty.entities.place",
}

from typing import TYPE_CHECKING, Self, final, override

from betty.asset_directories import maps
from betty.content_builder import ContentBuilderDefinition
from betty.content_builders.template import Template, TemplateBuild
from betty.entities.event import Event
from betty.entities.person import Person
from betty.entities.place import Place
from betty.factory import Manufacturable
from betty.jinja_filters.webpack_entry_point_js import WebpackEntryPointJs
from betty.localizables.gettext import _
from betty.project import Project
from betty.service_providers.webpack import Webpack

if TYPE_CHECKING:
    from betty.document import Document


@final
@ContentBuilderDefinition(
    "map",
    label=_("Map"),
    requires={
        Project.asset_directories.require(maps),
        Project.service_providers.require(Webpack),
        Project.jinja_filters.require(WebpackEntryPointJs),
    },
)
class Map(Template, Manufacturable):
    """
    An interactive map.

    .. plugin:: content-builder:map
    """

    @override
    @Project.require
    @classmethod
    async def new(cls, project: Project, /) -> Self:
        return cls(jinja=await project.jinja)

    @override
    async def build_template(self, document: Document) -> TemplateBuild:
        places = []
        if isinstance(document.resource, Event) and document.resource.place:
            places.append(document.resource.place)
        elif isinstance(document.resource, Person):
            places.extend(
                presence.event.place
                for presence in document.resource.presences
                if presence.public and presence.event.public and presence.event.place
            )
        elif isinstance(document.resource, Place):
            places.append(document.resource)
        places = [place for place in places if place.public]
        if places:
            return "component/maps/map.html.j2", {
                "places": places,
            }
        return None
