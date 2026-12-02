"""
Test utilities for :py:mod:`betty.services.plugin`.
"""

from __future__ import annotations

__lazy_modules__ = {"typing"}

from typing import Any

from betty.services.plugin import PluginServiceContainer
from betty.services.plugin.discovery import HasPluginDiscovery
from betty.test_utils.service_provider import DummyServiceContainer


class DummyPluginServiceContainer(
    DummyServiceContainer[HasPluginDiscovery], PluginServiceContainer
):
    """
    A dummy plugin service container.
    """

    def __init__(
        self, *args: Any, level: HasPluginDiscovery | None = None, **kwargs: Any
    ):
        super().__init__(*args, level=level or HasPluginDiscovery(), **kwargs)
