from __future__ import annotations

__lazy_modules__ = {"betty.about", "betty.requirement", "betty.service"}

from typing import TYPE_CHECKING, Any

from wrapt import decorator

from betty.about import is_dev, version
from betty.requirement import UnmetRequirement

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from betty.service import ServiceLevelCallable


@decorator
def require_dev[ReturnT](
    wrapped: ServiceLevelCallable[Any, Any, ReturnT],
    _instance: Any,
    args: Sequence[Any],
    kwargs: Mapping[str, Any],
    /,
) -> ReturnT:
    """
    Require a Betty development installation.
    """
    if is_dev:
        return wrapped(*args, **kwargs)
    raise UnmetRequirement(
        f"This requires a Betty development installation, but Betty {version} is installed."
    )
