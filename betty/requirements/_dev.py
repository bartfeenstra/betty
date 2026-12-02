from __future__ import annotations

__lazy_modules__ = {"betty.about", "betty.requirement", "betty.service"}

from betty.about import is_dev, version
from betty.functools.decor import Arg0Transformer
from betty.requirement import UnmetRequirement
from betty.service import ServiceLevel


@Arg0Transformer
def require_dev[ServiceLevelT: ServiceLevel](
    services: ServiceLevelT, /
) -> ServiceLevelT:
    if is_dev:
        return services
    raise UnmetRequirement(
        f"This requires a Betty development installation, but Betty {version} is installed."
    )
