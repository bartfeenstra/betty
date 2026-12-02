"""
The Betty Sphinx extension.
"""

from __future__ import annotations

__lazy_modules__ = {
    "asyncio",
    "betty.app",
    "betty.data",
    "betty.datas.aggregate.record",
    "betty.definition.cls",
    "betty.definition.human_facing",
    "betty.definition.ordered",
    "betty.factory",
    "betty.functools",
    "betty.localizer",
    "betty.machine_name",
    "betty.project",
    "betty.services.plugin.discovery",
    "collections.abc",
    "docutils",
    "functools",
    "pkgutil",
    "sphinx.util.parsing",
    "textwrap",
    "threading",
    "winuvloop",
}

from asyncio import gather
from collections.abc import Callable, Iterable, Mapping, MutableSequence, Sequence
from functools import cmp_to_key
from pkgutil import resolve_name
from textwrap import indent
from threading import Thread
from typing import TYPE_CHECKING, override

import winuvloop
from docutils import nodes
from sphinx.util.docutils import SphinxDirective
from sphinx.util.parsing import nested_parse_to_nodes

from betty.app import App
from betty.data import Data
from betty.datas.aggregate.record import RecordDefinition
from betty.definition.cls import ClsDefinition
from betty.definition.human_facing import HumanFacingDefinition
from betty.definition.ordered import OrderedDefinition
from betty.factory import DataManufacturable
from betty.functools import Result
from betty.localizer import default_localizer
from betty.machine_name import MachineName
from betty.project import Project
from betty.services.plugin.discovery import HasPluginDiscovery

if TYPE_CHECKING:
    from sphinx.application import Sphinx
    from sphinx.util.typing import ExtensionMetadata
    from ty_extensions import Intersection

    from betty.plugin import PluginDefinition
    from betty.serialize import Serializer


type NodesLike = nodes.Node | Iterable[nodes.Node] | None


def _to_thread[T](target: Callable[[], T]) -> T:
    result = Result(target)
    thread = Thread(target=result)
    thread.start()
    thread.join()
    return result.result()


type _Plugins = Mapping[MachineName, Mapping[MachineName, PluginDefinition]]


async def _get_plugins() -> _Plugins:
    async with Project.new_isolated() as project, project:
        return {
            plugin_type: {
                plugin.id: plugin async for plugin in project.plugins[plugin_type]
            }
            for plugin_type in project.plugins.keys()  # noqa: SIM118
        }


def _cmp_formats(left: Serializer, right: Serializer) -> int:
    if left.definition.id == "yaml":
        return -1
    if right.definition.id == "yaml":
        return 1
    return -1 if left.definition.id < right.definition.id else 1


async def _get_serializers() -> Sequence[Serializer]:
    async with App.new_isolated() as app, app:
        return sorted(
            await gather(*app.serializers),
            key=cmp_to_key(_cmp_formats),
        )


def _build_definition_list(
    definitions_nodes: Iterable[tuple[NodesLike, NodesLike]],
) -> nodes.Node:
    return nodes.definition_list(
        "",
        *[
            nodes.definition_list_item(
                "",
                nodes.term("", "", *_ensure_nodes(term_nodes)),
                nodes.definition("", *_ensure_nodes(definition_nodes)),
            )
            for term_nodes, definition_nodes in definitions_nodes
        ],
    )


def _ensure_nodes(nodes_like: NodesLike) -> Iterable[nodes.Node]:
    if nodes_like is None:
        return []
    if isinstance(nodes_like, nodes.Node):
        return [nodes_like]
    return nodes_like


class _PluginDirective(SphinxDirective):
    required_arguments = 1

    @override
    def run(self) -> list[nodes.Node]:
        # Right-strip periods to avoid D400 and D415 violations.
        argument = self.arguments[0].rstrip(".")
        try:
            plugin_type_id, plugin_id = argument.split(":")
        except ValueError:
            raise ValueError(
                f"The plugin directive requires a single argument that is a plugin type ID and a plugin ID, joined with a colon (:), but `{argument}` was given."
            ) from None
        plugins = _to_thread(lambda: winuvloop.run(_get_plugins()))
        plugin = plugins[MachineName(plugin_type_id)][MachineName(plugin_id)]
        return [
            self._build_summary(plugin),
            *self._build_metadata(
                plugin,  # ty:ignore[invalid-argument-type]
                plugins,
            ),
        ]

    def _build_summary(self, plugin: PluginDefinition) -> nodes.Node:
        summary_nodes, _ = self.parse_inline(
            f"The ``{plugin.id}`` :py:class:`{default_localizer.localize(plugin.definition.label).lower()} <{type(plugin).__module__}.{type(plugin).__qualname__}>` plugin."
        )
        if isinstance(plugin, HumanFacingDefinition):
            description = plugin.description
            if description:
                summary_nodes.append(nodes.Text(" "))
                summary_nodes.append(
                    nodes.Text(default_localizer.localize(description))
                )
        return nodes.paragraph("", "", *summary_nodes)

    def _build_metadata(
        self, plugin: Intersection[PluginDefinition, ClsDefinition], plugins: _Plugins
    ) -> list[nodes.Node]:
        cls = plugin.cls
        if issubclass(cls, DataManufacturable):
            configuration_content = f":py:class:`{cls.new_data_cls().__name__} <{cls.new_data_cls().__module__}.{cls.new_data_cls().__qualname__}>`"
        else:
            configuration_content = "*not configurable*"
        content = f"""
.. list-table::
   :widths: 20 10
   :header-rows: 0

   * - Plugin ID
     - ``{plugin.id}``
   * - Class
     - :py:class:`{plugin.cls.__name__} <{plugin.cls.__module__}.{plugin.cls.__qualname__}>`
   * - Configuration
     - {configuration_content}
"""
        if isinstance(plugin, OrderedDefinition):
            if after_content := self._build_other_plugins_references([
                after_plugin
                for plugin_id in filter(plugin.after, plugins[plugin.definition.id])
                if (after_plugin := plugins[plugin.definition.id][plugin_id])
                and isinstance(after_plugin, ClsDefinition)
            ]):
                content += f"""
   * - Comes after
{after_content}
"""
            if before_content := self._build_other_plugins_references([
                before_plugin
                for plugin_id in filter(plugin.before, plugins[plugin.definition.id])
                if (before_plugin := plugins[plugin.definition.id][plugin_id])
                and isinstance(before_plugin, ClsDefinition)
            ]):
                content += f"""
   * - Comes before
{before_content}
"""
        return nested_parse_to_nodes(
            self.state,
            content,
            offset=self.content_offset,
        )

    def _build_other_plugins_references(
        self, plugins: Iterable[Intersection[PluginDefinition, ClsDefinition]]
    ) -> str:
        contents = [
            f":py:class:`{plugin.id} <{plugin.cls.__module__}.{plugin.cls.__qualname__}>`"
            for plugin in sorted(plugins, key=lambda plugin: plugin.id)
        ]
        if not contents:
            return ""
        if len(contents) == 1:
            return f"     - {contents[0]}"
        content = [f"     - * {contents[0]}"]
        for dependency_content in contents[1:]:
            content.append(f"       * {dependency_content}")
        return "\n".join(content)


class _PluginTypeDirective(SphinxDirective):
    required_arguments = 1

    @override
    def run(self) -> list[nodes.Node]:
        # Right-strip periods to avoid D400 and D415 violations.
        plugin_type_id = self.arguments[0].rstrip(".")
        plugin_type = HasPluginDiscovery().plugins[plugin_type_id].type
        plugins = _to_thread(lambda: winuvloop.run(_get_plugins()))
        return [
            self._build_summary(plugin_type),
            *self._build_metadata(plugin_type),
            *self._build_builtin_plugins(plugin_type, plugins),
        ]

    def _build_summary(self, plugin_type: type[PluginDefinition]) -> nodes.Node:
        summary_node = nodes.paragraph(
            "",
            "",
            nodes.Text(
                f"The {default_localizer.localize(plugin_type.definition.label).lower()} plugin type."
            ),
        )
        description = plugin_type.definition.description
        if description:
            summary_node.append(nodes.Text(" "))
            summary_node.append(nodes.Text(default_localizer.localize(description)))
        return summary_node

    def _build_metadata(self, plugin_type: type[PluginDefinition]) -> list[nodes.Node]:
        return nested_parse_to_nodes(
            self.state,
            f"""
.. list-table::
   :widths: 20 10
   :header-rows: 0

   * - Plugin type ID
     - ``{plugin_type.definition.id}``
   * - Definition
     - :py:class:`@{plugin_type.__name__}(...) <{plugin_type.__module__}.{plugin_type.__qualname__}>`
""",
            offset=self.content_offset,
        )

    def _build_builtin_plugins(
        self, plugin_type: type[PluginDefinition], plugins: _Plugins
    ) -> list[nodes.Node]:
        return [
            nodes.paragraph(
                "",
                "",
                nodes.Text(
                    f"Built-in {default_localizer.localize(plugin_type.definition.label_plural).lower()}:"
                ),
            ),
            _build_definition_list([
                self._build_builtin_plugin_definition(plugin)
                for plugin in sorted(
                    plugins[plugin_type.definition.id].values(),
                    key=lambda plugin: plugin.id,
                )
                if isinstance(plugin, ClsDefinition)
            ]),
        ]

    def _build_builtin_plugin_definition(
        self, plugin: Intersection[PluginDefinition, ClsDefinition]
    ) -> tuple[NodesLike, NodesLike]:
        term_nodes, _ = self.parse_inline(
            f"{plugin.id} (:py:class:`{plugin.cls.__name__} <{plugin.cls.__module__}.{plugin.cls.__qualname__}>`)"
        )
        definition_nodes: MutableSequence[nodes.Node] | None = None
        if isinstance(plugin, HumanFacingDefinition):
            definition_nodes = [nodes.Text(default_localizer.localize(plugin.label))]
            if plugin.description:
                definition_nodes.append(
                    nodes.Text(f": {default_localizer.localize(plugin.description)}")
                )
        return term_nodes, definition_nodes


class _PluginTypesDirective(SphinxDirective):
    @override
    def run(self) -> list[nodes.Node]:
        return [
            _build_definition_list([
                self._build_builtin_plugin_type_definition(plugin_type.type)
                for plugin_type in sorted(
                    HasPluginDiscovery().plugins,
                    key=lambda plugin_type: plugin_type.type.definition.label.localize(
                        default_localizer
                    ),
                )
            ]),
        ]

    def _build_builtin_plugin_type_definition(
        self, plugin_type: type[PluginDefinition]
    ) -> tuple[NodesLike, NodesLike]:
        term_nodes, _ = self.parse_inline(
            f":py:class:`{default_localizer.localize(plugin_type.definition.label)} <{plugin_type.__module__}.{plugin_type.__qualname__}>` (``{plugin_type.definition.id}``)"
        )
        description = plugin_type.definition.description
        if description:
            return term_nodes, nodes.Text(default_localizer.localize(description))
        return term_nodes, None


class _DataDirective(SphinxDirective):
    required_arguments = 1

    @override
    def run(self) -> list[nodes.Node]:
        # Right-strip periods to avoid D400 and D415 violations.
        cls_name = self.arguments[0].rstrip(".")
        cls = resolve_name(cls_name)
        assert issubclass(cls, Data)
        data = cls.definition
        content = ""

        if isinstance(data, RecordDefinition) and data.fields:
            content += """
Data
====
"""
            for field_selector, field in sorted(
                data.fields.items(),
                key=lambda field: (field[1].optional, field[0].element),
            ):
                primary_label = field.data.label if field.label is None else field.label
                content += f"""
                
``{field_selector.operator}`` :sup:`{"optional" if field.optional else "required"}`

    **{default_localizer.localize(primary_label)}**
"""
                primary_description = (
                    field.data.description
                    if field.description is None
                    else field.description
                )
                if primary_description is not None:
                    content += f"""
    {default_localizer.localize(primary_description)}
"""
                if field.data.cls:
                    value = f":py:class:`{field.data.cls.__name__} <{field.data.cls.__module__}.{field.data.cls.__qualname__}>`"
                else:
                    value = "<complex type>"
                content += f"""

    Value: {value}
"""
                if field.label is not None:
                    content += f"""
    *{default_localizer.localize(field.data.label)}*
"""
                if field.description is not None and field.data.description is not None:
                    content += f"""
    *{default_localizer.localize(field.data.description)}*
"""

        if data.samples:
            examples_label = "Examples" if len(data.samples) > 1 else "Example"
            content += f"""
{examples_label}
{"".join(["=" * len(examples_label)])}

"""
            serializers = _to_thread(lambda: winuvloop.run(_get_serializers()))
            for sample in data.samples:
                example_content = ""
                if len(data.samples) > 1:
                    example_label = default_localizer.localize(sample.label)
                    example_content += f"""
{example_label}
{"".join(["-" * len(example_label)])}
"""
                example_content += """
.. tab-set::

"""
                portable = data.dump(sample.subject)
                for serializer in serializers:
                    serialized = serializer.dump(portable)
                    example_content += f"""
   .. tab-item:: {default_localizer.localize(serializer.definition.label)}

      .. code-block:: {serializer.definition.id}

{indent(serialized, " " * 10)}
"""
                content += example_content

        return nested_parse_to_nodes(
            self.state,
            content,
            offset=self.content_offset,
        )


def setup(app: Sphinx) -> ExtensionMetadata:
    """
    Implement Sphinx's extension setup.
    """
    app.add_directive("data", _DataDirective)
    app.add_directive("plugin", _PluginDirective)
    app.add_directive("plugin_type", _PluginTypeDirective)
    app.add_directive("plugin_types", _PluginTypesDirective)

    return {
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
