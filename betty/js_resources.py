"""
JavaScript resource plugins.
"""

from __future__ import annotations

__lazy_modules__ = {"typing"}

from typing import Final

from betty.html.js import JsResourceDefinition

webpack_entry_point_loader: Final[JsResourceDefinition] = JsResourceDefinition(
    "webpack-entry-point-loader", resource="betty-static:///js/webpack-entry-loader.js"
)
