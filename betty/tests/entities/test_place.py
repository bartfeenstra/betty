from __future__ import annotations

__lazy_modules__ = {
    "betty.associations.to_one",
    "betty.entities.enclosure",
    "betty.entities.event",
    "betty.entities.place",
    "betty.entities.place_name",
    "betty.localizer",
    "betty.place_types.hamlet",
    "geopy",
    "pytest",
}

import pytest
from geopy import Point

from betty.associations.to_one import MissingAssociate, Placeholder
from betty.entities.enclosure import Enclosure
from betty.entities.event import Event
from betty.entities.place import Place
from betty.entities.place_name import PlaceName
from betty.localizer import default_localizer
from betty.place_types.hamlet import Hamlet


class TestPlace:
    def test_label__minimal(self) -> None:
        assert default_localizer.localize(Place().label)

    def test_label__with_name(self) -> None:
        assert (
            default_localizer.localize(Place(names=[PlaceName("My First Place")]).label)
            == "My First Place"
        )

    def test_place_type__default(self) -> None:
        sut = Place()
        assert sut.place_type is None

    def test___init____with_events(self) -> None:
        event = Event()
        sut = Place(events=[event])
        assert list(sut.events) == [event]
        assert event.place is sut

    def test___init____with_enclosed_by(self) -> None:
        enclosure = Enclosure(encloses=Placeholder, enclosed_by=Place())
        sut = Place(enclosed_by=[enclosure])
        assert list(sut.enclosed_by) == [enclosure]
        assert enclosure.encloses is sut

    def test___init____with_encloses(self) -> None:
        enclosure = Enclosure(encloses=Place(), enclosed_by=Placeholder)
        sut = Place(encloses=[enclosure])
        assert list(sut.encloses) == [enclosure]
        assert enclosure.enclosed_by is sut

    def test___init____with_place_type(self) -> None:
        place_type = Hamlet()
        sut = Place(place_type=place_type)
        assert sut.place_type is place_type

    def test_place_type(self) -> None:
        place_type = Hamlet()
        sut = Place()
        sut.place_type = place_type
        assert sut.place_type is place_type

    def test_events(self) -> None:
        sut = Place()
        event = Event()
        sut.events.add(event)
        assert event in sut.events
        assert sut == event.place
        sut.events.remove(event)
        assert list(sut.events) == []
        assert event.place is None

    def test_enclosed_by(self) -> None:
        sut = Place()
        assert list(sut.enclosed_by) == []
        enclosed_by = Place()
        enclosure = Enclosure(encloses=sut, enclosed_by=enclosed_by)
        assert enclosure in sut.enclosed_by
        assert sut == enclosure.encloses
        sut.enclosed_by.remove(enclosure)
        assert list(sut.enclosed_by) == []
        with pytest.raises(MissingAssociate):
            enclosure.encloses  # noqa: B018

    def test_encloses(self) -> None:
        sut = Place()
        assert list(sut.encloses) == []
        encloses = Place()
        enclosure = Enclosure(encloses=encloses, enclosed_by=sut)
        assert enclosure in sut.encloses
        assert sut == enclosure.enclosed_by
        sut.encloses.remove(enclosure)
        assert list(sut.encloses) == []
        with pytest.raises(MissingAssociate):
            enclosure.enclosed_by  # noqa: B018

    def test_id(self) -> None:
        sut = Place(id="my-first-place")
        assert sut.id == "my-first-place"

    def test_links(self) -> None:
        sut = Place()
        assert list(sut.links) == []

    def test_names(self) -> None:
        sut = Place()
        assert sut.names is sut.names

    def test_coordinates(self) -> None:
        sut = Place()
        coordinates = Point()
        sut.coordinates = coordinates
        assert sut.coordinates == coordinates
