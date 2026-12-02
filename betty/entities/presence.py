"""
Data types for people's presences at events.
"""

from __future__ import annotations

__lazy_modules__ = {"betty.privacy.resolve"}

from typing import TYPE_CHECKING, final, override

from betty.associations.to_one import ToOne, ToOneAssociate
from betty.entity import Entity, EntityDefinition
from betty.freezers.attr import AttrFreezable
from betty.localizables.gettext import _, ngettext
from betty.privacy import Privacy
from betty.privacy.resolve import merge_secondary_privacies

if TYPE_CHECKING:
    from betty.entities.event import Event
    from betty.entities.person import Person
    from betty.localizer import AnyLocalizable
    from betty.machine_name import ResolvableMachineName
    from betty.role import Role


@final
@EntityDefinition(
    "presence",
    label=_("Presence"),
    label_plural=_("Presences"),
    label_countable=ngettext("{count} presence", "{count} presences"),
    description=_("A person's presence at an event."),
    public_facing=False,
)
class Presence(AttrFreezable, Entity):
    """
    .. plugin:: entity:presence.
    """

    person = ToOne["Person"](
        "betty.entities.person:Person",
        "presences",
        label=_("Person"),
    )
    """
    The person whose presence is described.
    """

    event = ToOne["Event"](
        "betty.entities.event:Event",
        "presences",
        label=_("Event"),
    )
    """
    The event the person was present at.
    """

    def __init__(
        self,
        /,
        person: ToOneAssociate[Person],
        role: Role | None,
        event: ToOneAssociate[Event],
        *,
        id: ResolvableMachineName | None = None,  # noqa: A002
        privacy: Privacy = Privacy.UNDETERMINED,
    ):
        super().__init__(id=id, privacy=privacy)
        self.person = person
        self.role = role
        """
        The role the person performed at the event.
        """
        self.event = event

    @override
    @property
    def label(self) -> AnyLocalizable:
        return _("Presence of {person} at {event}").format(
            person=self.person.label,
            event=self.event.label,
        )

    @override
    def _get_effective_privacy(self) -> Privacy:
        return merge_secondary_privacies(
            super()._get_effective_privacy(),
            self.person,
            self.event,
        )
