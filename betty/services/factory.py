"""
Object factory services.
"""

from __future__ import annotations

from betty.factory import Factory
from betty.service_level import ServiceLevel
from betty.services.simple import service


class HasFactory(ServiceLevel):
    """
    A service level that provides an object factory.
    """

    @service
    def factory(self) -> Factory:
        """
        The object factory.
        """
        return Factory(self)
