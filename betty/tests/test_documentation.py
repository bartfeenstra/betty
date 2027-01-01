__lazy_modules__ = {
    "ast",
    "betty.app",
    "betty.console",
    "betty.definition.cls",
    "betty.dirs",
    "betty.fqn",
    "betty.localizer",
    "betty.plugin",
    "betty.services.plugin.discovery",
    "betty.test.conftest",
    "collections.abc",
    "pathlib",
    "pytest",
    "re",
    "sphinx.errors",
    "sphinx.util",
    "typing",
}

import ast
import builtins
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from sphinx.errors import ExtensionError
from sphinx.util import import_object

from betty.app import App
from betty.console import CommandDefinition
from betty.definition.cls import ClsDefinition
from betty.dirs import root_directory
from betty.fqn import Fqn
from betty.localizer import default_localizer
from betty.plugin import PluginDefinition
from betty.services.plugin.discovery import HasPluginDiscovery
from betty.test.conftest import NewIsolatedApp, NewIsolatedProject
from betty.tests.conftest import static_test


class TestDocumentation:
    async def test_should_contain_console_help(self, isolated_app: App) -> None:
        with open(
            root_directory / "documentation" / "usage" / "console.rst", encoding="utf-8"
        ) as f:
            actual = f.read()
        async for command in isolated_app.plugins[CommandDefinition]:
            if command.id.startswith("dev-"):
                continue
            assert command.id in actual
            assert default_localizer.localize(command.label) in actual


class TestPluginDocumentation:
    def _match_module(self, target: Any) -> bool:
        module = getattr(target, "__module__", "")
        assert isinstance(module, str)
        return module.startswith("betty")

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
            f'Failed to find the "{directive}" directive in the docstring for {Fqn(plugin_type)}'
        )

    def _test_plugin(self, plugin: PluginDefinition) -> None:
        if plugin.id.startswith("-"):
            return
        if isinstance(plugin, ClsDefinition) and self._match_module(plugin.cls):
            docstring = plugin.cls.__doc__ or ""
            directive = f".. plugin:: {plugin.definition.id}:{plugin.id}"
            assert directive in docstring, (
                f'Failed to find the "{directive}" directive in the docstring for {Fqn(plugin.cls)}'
            )


class TestDocstringSphinxReferences:
    @static_test
    async def test(self, subtests: pytest.Subtests) -> None:
        for directory, _, file_names in (root_directory / "betty").walk():
            for file_name in file_names:
                if file_name.endswith(".py"):
                    await self._assert_docstring_file(directory / file_name, subtests)

    async def _assert_docstring_file(
        self, file: Path, subtests: pytest.Subtests
    ) -> None:
        with open(file, encoding="utf-8") as f:
            source = f.read()
        module = ast.parse(source)
        for node in ast.walk(module):
            if isinstance(
                node,
                ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef | ast.Module,
            ):
                docstring = ast.get_docstring(node)
                if docstring is None:
                    continue
                await _assert_sphinx_references(file, docstring, subtests)


class TestDocumentationSphinxReferences:
    @static_test
    async def test(self, subtests: pytest.Subtests) -> None:
        for directory, _, file_names in (root_directory / "documentation").walk():
            for file_name in file_names:
                if file_name.endswith(".rst"):
                    await self._assert_rst_file(directory / file_name, subtests)

    async def _assert_rst_file(self, file: Path, subtests: pytest.Subtests) -> None:
        with open(file, encoding="utf-8") as f:
            documentation = f.read()
        await _assert_sphinx_references(file, documentation, subtests)


def _normalize_sphinx_ref(ref: str) -> str:
    return ref.lstrip("~")


def _sphinx_refs(source: str, ref_tag: str) -> Iterator[tuple[str, str]]:
    for match in re.finditer(
        f"(:{ref_tag}:`[^`]+?<([^`]+?)>`)|(:{ref_tag}:`([^`]+?)`)", source
    ):
        if match.group(1) is None:
            yield match.group(3), _normalize_sphinx_ref(match.group(4))
        else:
            yield match.group(1), _normalize_sphinx_ref(match.group(2))


async def _assert_sphinx_references(
    file: Path, source: str, subtests: pytest.Subtests
) -> None:
    for ref_tag in (
        "mod",
        "func",
        "data",
        "const",
        "class",
        "meth",
        "type",
        "exc",
        "obj",
    ):
        for py_ref, py_ref_target in _sphinx_refs(source, ref_tag):
            if py_ref_target in builtins.__dict__:
                return
            if (
                "." in py_ref_target
                and py_ref_target.split(".")[0] in builtins.__dict__
            ):
                return
            try:
                import_object(py_ref_target)
            except ExtensionError as error:  # pragma: no cover
                with subtests.test():
                    raise AssertionError(
                        f"Cannot import {py_ref} as mentioned by {py_ref} in {file}."
                    ) from error

    for doc_ref, doc_ref_target in _sphinx_refs(source, "doc"):
        doc_path = root_directory.joinpath(
            "documentation", *doc_ref_target.split("/")
        ).with_suffix(".rst")
        if not doc_path.is_file():
            with subtests.test():
                raise AssertionError(
                    f'Cannot find documentation page "{doc_ref_target}" as mentioned by {doc_ref} in {file}.'
                )
