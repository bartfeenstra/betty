"""
Runtime inspection of Python data.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.types", "typing"}

from typing import Any, TypeIs

from betty.types import (
    RuntimeCheckableMapping,
    RuntimeCheckableSequence,
    runtime_checkable_mapping_types,
    runtime_checkable_sequence_types,
)


def is_runtime_checkable_sequence(value: Any, /) -> TypeIs[RuntimeCheckableSequence]:
    """
    Check that a value is a sequence of a type checkable at runtime.
    """
    return isinstance(value, runtime_checkable_sequence_types)


def is_runtime_checkable_mapping(value: Any, /) -> TypeIs[RuntimeCheckableMapping]:
    """
    Check that a value is a mapping of a type checkable at runtime.
    """
    return isinstance(value, runtime_checkable_mapping_types)
