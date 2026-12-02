"""
Provide the Documentation API.
"""

from __future__ import annotations

__lazy_modules__ = {
    "asyncio",
    "betty.dirs",
    "betty.exception",
    "betty.user",
    "multiprocessing",
    "shutil",
    "sphinx.application",
    "sphinx.ext.autodoc",
}

import multiprocessing
from asyncio import to_thread
from shutil import copytree
from typing import TYPE_CHECKING

from sphinx.application import Sphinx
from sphinx.ext.autodoc import MethodDocumenter

from betty.dirs import root_directory
from betty.exception import HumanFacingException
from betty.user import Severity

if TYPE_CHECKING:
    from pathlib import Path

    from betty.user.ui import Ui


async def _ensure_www_directory(
    output_directory: Path, cache_directory: Path, *, ui: Ui
) -> None:
    if not output_directory.exists():
        await _build(output_directory, cache_directory, ui=ui)


async def _build(output_directory: Path, cache_directory: Path, *, ui: Ui) -> None:
    output_directory.mkdir(exist_ok=True, parents=True)
    # sphinx-apidoc must output to the documentation directory, but because we do not want
    # to 'pollute' that with generated files that must not be committed, do our work in a
    # dedicated cache directory.
    source_directory = cache_directory / "source"
    await to_thread(copytree, root_directory / "documentation", source_directory)
    sphinx_app = Sphinx(
        buildername="dirhtml",
        confdir=str(source_directory),
        doctreedir=str(cache_directory / ".doctrees"),
        outdir=str(output_directory),
        parallel=multiprocessing.cpu_count(),
        srcdir=str(source_directory),
        verbosity=9 if ui.shows(Severity.DEBUG) else 0,
        warningiserror=True,
    )
    # Work around a bug in Sphinx where MethodDocumenter.can_document_member would erroneously consider our descriptors
    # as methods resulting in errors being raised because said descriptors are not callable and do not have a signature.
    original_can_document_member = MethodDocumenter.can_document_member
    MethodDocumenter.can_document_member = (  # ty:ignore[invalid-assignment]
        lambda member, membername, isattr, parent: (
            original_can_document_member(member, membername, isattr, parent)
            and callable(member)
        )
    )
    try:
        sphinx_app.build()
    finally:
        MethodDocumenter.can_document_member = original_can_document_member  # ty:ignore[invalid-assignment]
    if sphinx_app.statuscode != 0:
        raise HumanFacingException("Sphinx failed.")
