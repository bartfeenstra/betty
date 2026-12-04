"""
The box content plugin.
"""

from __future__ import annotations

__lazy_modules__ = {"asyncio", "betty.content_builders.render"}

from asyncio import gather
from typing import TYPE_CHECKING, Self, final, override

from betty.attrs.owner import OwnerAttr
from betty.attrs.plugin_manufacturer_sequence import (
    new_plugin_manufacturer_sequence_attr,
)
from betty.classtools.init import Init
from betty.content_builder import (
    ContentBuilder,
    ContentBuilderDefinition,
    ContentBuilderManufacturer,
    ResolvableContentBuilderManufacturer,
    build,
)
from betty.content_builders.render import Render, RenderConfig
from betty.content_builders.template import Template, TemplateBuild
from betty.datas.aggregate.record.object import Object, ObjectDefinition
from betty.datas.str import StrDefinition
from betty.factory import DataManufacturable
from betty.freezers.attr import AttrFreezable
from betty.localizables.gettext import _
from betty.project import Project
from betty.sample import Sample, Size

if TYPE_CHECKING:
    from betty.document import Document
    from betty.jinja import Environment
    from betty.service import ServiceLevel


class _BoxConfig(Init):
    min_height = OwnerAttr(StrDefinition(label=_("Minimum height"))).optional
    max_height = OwnerAttr(StrDefinition(label=_("Maximum height"))).optional
    height = OwnerAttr(StrDefinition(label=_("Height"))).optional
    min_width = OwnerAttr(StrDefinition(label=_("Minimum width"))).optional
    max_width = OwnerAttr(StrDefinition(label=_("Maximum width"))).optional
    width = OwnerAttr(StrDefinition(label=_("Width"))).optional


@final
@ObjectDefinition(
    label=_("Box configuration"),
    samples=(
        Sample(lambda: BoxConfig(), label="Minimal", size=Size.MINIMAL),
        Sample(
            lambda: BoxConfig(
                ContentBuilderManufacturer(Render, RenderConfig("Hello, world!")),
                min_height="100px",
                max_height="1000px",
                height="500px",
                min_width="100px",
                max_width="1000px",
                width="500px",
            ),
            label="Full",
            size=Size.FULL,
        ),
    ),
    manufacturer=lambda **fields: BoxConfig(*fields.pop("content"), **fields),
)
class BoxConfig(_BoxConfig, Object, AttrFreezable):
    """
    Configuration for :py:class:`betty.content_builders.box.Box`.

    .. data:: betty.content_builders.box:BoxConfig
    """

    content = new_plugin_manufacturer_sequence_attr(
        ContentBuilderManufacturer, label=_("Content")
    )
    """
    The content within this box.
    """

    def __init__(
        self,
        *content: ResolvableContentBuilderManufacturer,
        min_height: str | None = None,
        max_height: str | None = None,
        height: str | None = None,
        min_width: str | None = None,
        max_width: str | None = None,
        width: str | None = None,
    ):
        super().__init__()
        self.content = content
        self.min_height = min_height
        self.max_height = max_height
        self.height = height
        self.min_width = min_width
        self.max_width = max_width
        self.width = width


@final
@ContentBuilderDefinition("box", label=_("Box"))
class Box(_BoxConfig, Template, DataManufacturable[BoxConfig]):
    """
    .. plugin:: content-builder:box.
    """

    def __init__(
        self,
        /,
        *content: ContentBuilder,
        jinja: Environment,
        min_height: str | None = None,
        max_height: str | None = None,
        height: str | None = None,
        min_width: str | None = None,
        max_width: str | None = None,
        width: str | None = None,
    ):
        super().__init__(jinja=jinja)
        self._content = tuple(content)
        self.min_height = min_height
        self.max_height = max_height
        self.height = height
        self.min_width = min_width
        self.max_width = max_width
        self.width = width

    @override
    @classmethod
    def new_data_cls(cls) -> type[BoxConfig]:
        return BoxConfig

    @override
    # @todo Extract these as service mix-ins.
    @Project.jinja.require
    @classmethod
    async def new(
        cls, services: ServiceLevel, jinja: Environment, data: BoxConfig, /
    ) -> Self:
        content = gather(
            *map(
                services.factory.new,
                map(ContentBuilderManufacturer.resolve, data.content),
            )
        )
        return cls(
            *content,
            min_height=data.min_height,
            max_height=data.max_height,
            height=data.height,
            min_width=data.min_width,
            max_width=data.max_width,
            width=data.width,
            jinja=jinja,
        )

    @override
    async def build_template(self, document: Document) -> TemplateBuild:
        content = await build(document, self._content)
        if content is None:
            return None
        return "component/box.html.j2", {
            "box_content": content,
            "box_min_height": self.min_height,
            "box_max_height": self.max_height,
            "box_height": self.height,
            "box_min_width": self.min_width,
            "box_max_width": self.max_width,
            "box_width": self.width,
        }
