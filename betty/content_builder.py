"""
The content builder API.
"""

from __future__ import annotations

__lazy_modules__ = {"markupsafe"}

from abc import ABCMeta, abstractmethod
from typing import TYPE_CHECKING, final

from markupsafe import Markup

from betty.definition import HasDefinition
from betty.definition.cls import ClsDefinition
from betty.definition.human_facing import HumanFacingDefinition
from betty.localizables.gettext import _, ngettext
from betty.plugin import PluginDefinition, PluginTypeDefinition
from betty.plugin.factory import (
    PluginManufacturer,
    PluginManufacturerDefinition,
    ResolvablePluginManufacturer,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

    from betty.document import Document
    from betty.localizer import AnyLocalizable
    from betty.machine_name import ResolvableMachineName
    from betty.requirement import Requires


class ContentBuilder(HasDefinition["ContentBuilderDefinition"], metaclass=ABCMeta):
    """
    A content builder plugin.
    """

    @abstractmethod
    async def build(self, *, document: Document) -> str | None:
        """
        Render the content.
        """


@final
@PluginTypeDefinition(
    "content-builder",
    label=_("Content builder"),
    label_plural=_("Content builders"),
    label_countable=ngettext("{count} content builder", "{count} content builders"),
)
class ContentBuilderDefinition(
    HumanFacingDefinition, ClsDefinition[ContentBuilder], PluginDefinition
):
    """
    .. plugin_type:: content-builder.
    """

    def __init__(
        self,
        content_builder_id: ResolvableMachineName,
        *,
        label: AnyLocalizable,
        auto: bool = False,
        description: AnyLocalizable | None = None,
        requires: Requires = (),
    ):
        super().__init__(
            content_builder_id,
            auto=auto,
            label=label,
            description=description,
            requires=requires,
        )


@final
@PluginManufacturerDefinition(ContentBuilderDefinition)
class ContentBuilderManufacturer(
    PluginManufacturer[ContentBuilderDefinition, ContentBuilder]
):
    """
    The content builder manufacturer.
    """


type ResolvableContentBuilderManufacturer = ResolvablePluginManufacturer[
    ContentBuilderDefinition, ContentBuilderManufacturer
]


async def build(
    document: Document, contents: Iterable[ContentBuilder], /
) -> Markup | None:
    """
    Build content for the given document and contents.
    """
    built = "".join([
        await content.build(document=document) or "" for content in contents
    ]).strip()
    if built:
        return Markup(built)
    return None
