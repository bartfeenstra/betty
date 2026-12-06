"""
Requirements used when developing Betty itself.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.about", "betty.requirement", "betty.service"}


from betty.about import is_dev, version
from betty.requirement import UnmetRequirement
from betty.service import ServiceLevel
from betty.wrapt import Arg0Pipe


def _require_dev(_arg: ServiceLevel, /) -> bool:
    if is_dev:
        return True
    raise UnmetRequirement(
        f"This requires a Betty development installation, but Betty {version} is installed."
    )


# @todo Arg0Vent
require_dev = Arg0Pipe(_require_dev, ServiceLevel)
"""
Require a Betty development installation.
"""
