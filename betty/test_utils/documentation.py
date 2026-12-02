"""
Documentation testing utilities.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.definition.cls",
    "betty.importlib",
    "betty.services.plugin.discovery",
}

from typing import TYPE_CHECKING, Any

from betty.definition.cls import ClsDefinition
from betty.importlib import fully_qualified_name
from betty.services.plugin.discovery import HasPluginDiscovery

if TYPE_CHECKING:
    import pytest

    from betty.plugin import PluginDefinition
    from betty.test_utils.conftest import NewIsolatedApp, NewIsolatedProject


class PluginDocumentationTestBase:
    """
    Test a module's plugin and plugin type documentation.
    """

    _module: str

    def _match_module(self, target: Any) -> bool:
        module = getattr(target, "__module__", "")
        assert isinstance(module, str)
        return module.startswith(self._module)

    async def test(
        self,
        new_isolated_app: NewIsolatedApp,
        new_isolated_project: NewIsolatedProject,
        subtests: pytest.Subtests,
    ) -> None:
        """
        Test the plugin and plugin type documentation.
        """
        async with (
            new_isolated_app() as app,
            app,
            new_isolated_project(app=app) as project,
            project,
        ):
            for plugin_type in HasPluginDiscovery().plugins:
                with subtests.test():
                    self._test_plugin_type(plugin_type.type)
                async for plugin in project.plugins[plugin_type.type]:
                    with subtests.test():
                        self._test_plugin(plugin)

    def _test_plugin_type(self, plugin_type: type[PluginDefinition]) -> None:
        if not self._match_module(plugin_type):
            return
        if plugin_type.definition.id.startswith("-"):
            return
        docstring = plugin_type.__doc__ or ""
        directive = f".. plugin_type:: {plugin_type.definition.id}"
        assert directive in docstring, (
            f'Failed to find the "{directive}" directive in the docstring for {fully_qualified_name(plugin_type)}'
        )

    def _test_plugin(self, plugin: PluginDefinition) -> None:
        if plugin.id.startswith("-"):
            return
        if isinstance(plugin, ClsDefinition) and self._match_module(plugin.cls):
            docstring = plugin.cls.__doc__ or ""
            directive = f".. plugin:: {plugin.definition.id}:{plugin.id}"
            assert directive in docstring, (
                f'Failed to find the "{directive}" directive in the docstring for {fully_qualified_name(plugin.cls)}'
            )
