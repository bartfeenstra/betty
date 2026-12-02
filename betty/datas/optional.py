"""
Optional data.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.porters.data_proxy",
    "betty.porters.optional",
    "betty.sample",
}

from typing import final

from betty.data import DataDefinition
from betty.porters.data_proxy import DataDefinitionProxyPorter
from betty.porters.optional import OptionalPorter
from betty.sample import Sample, Size


@final
class OptionalDefinition[DataT](DataDefinition[DataT | None]):
    """
    Wrap another data definition to make it optional, e.g. allow ``None``.
    """

    def __init__(self, proxied: DataDefinition[DataT], /):
        super().__init__(
            label=proxied.label,
            description=proxied.description,
            porter=OptionalPorter(
                DataDefinitionProxyPorter(
                    proxied,  # ty:ignore[invalid-argument-type]
                )
            ),
            samples=(
                Sample(lambda: None, label="Minimal", size=Size.MINIMAL),
                proxied.samples,
            ),
        )
