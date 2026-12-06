"""
Service requirements.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final, final

from betty.requirement import UnmetRequirement
from betty.wrapt import Arg0Pipe

if TYPE_CHECKING:
    from collections.abc import Sequence

    from betty.localizer import AnyLocalizable
    from betty.service import ServiceLevel, ServiceManager
    from betty.user.location import Locator


class UnmetServiceRequirement(UnmetRequirement):
    """
    Raised when a requirement on a service is not met.
    """

    def __init__(
        self,
        service: ServiceManager,
        message: AnyLocalizable,
        *,
        locators: Sequence[Locator] = (),
    ):
        super().__init__(message, locators=locators)
        self.service: Final[ServiceManager] = service
        """
        The service for which the error was raised.
        """


@final
class ServiceLevelRequirementGetter:
    """
    A class/instance attribute to get a requirement on a service level.
    """

    def __get__[ServiceLevelT: ServiceLevel](
        self, instance: None, owner: type[ServiceLevelT]
    ):
        return Arg0Pipe()
