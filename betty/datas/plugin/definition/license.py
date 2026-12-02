"""
License definition data.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.freezers.init"}

from typing import TYPE_CHECKING, Any, final, override

from betty.attrs.localizable import new_localizable_attr
from betty.datas.definition.human_facing import HumanFacingDefinitionConfig
from betty.datas.plugin.definition import (
    PluginDefinitionConfig,
    PluginDefinitionConfigDefinition,
)
from betty.freezers.init import FrozenOnInit
from betty.license import License, LicenseDefinition
from betty.localizables.gettext import _
from betty.sample import Sample

if TYPE_CHECKING:
    from betty.localizer import AnyLocalizable


@final
@PluginDefinitionConfigDefinition(
    LicenseDefinition,
    samples=(
        Sample(
            lambda: LicenseDefinitionConfig(
                id="my-first-license",
                label="My First License",
                summary="My First License is my first license",
                text="My First License is my first license, and allows you o…",
            ),
            label="Default",
        )
    ),
)
class LicenseDefinitionConfig(
    HumanFacingDefinitionConfig[LicenseDefinition],
    PluginDefinitionConfig[LicenseDefinition],
):
    """
    Configure a :py:class:`betty.license.LicenseDefinition`.

    .. data:: betty.datas.license_definition:LicenseDefinitionConfig
    """

    summary = new_localizable_attr(label=_("Summary"))
    text = new_localizable_attr(label=_("Text"))

    def __init__(
        self,
        *,
        summary: AnyLocalizable,
        text: AnyLocalizable,
        **kwargs: Any,
    ):
        super().__init__(**kwargs)
        self.summary = summary
        self.text = text

    @override
    def new_definition(self) -> LicenseDefinition:
        configuration = self

        @LicenseDefinition(
            self.id,
            label=self.label,
            description=self.description,
        )
        class _LicenseDefinitionConfigLicense(License, FrozenOnInit):
            @override
            @property
            def summary(self) -> AnyLocalizable:
                return configuration.summary

            @override
            @property
            def text(self) -> AnyLocalizable:
                return configuration.text

        return _LicenseDefinitionConfigLicense.definition
