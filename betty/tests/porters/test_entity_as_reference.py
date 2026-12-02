__lazy_modules__ = {"betty.porters.entity_as_reference", "betty.test_utils.entity"}

from betty.porters.entity_as_reference import EntityAsReferencePorter
from betty.test_utils.entity import DummyEntityOne


class TestEntityAsReferencePorter:
    def test_load(self) -> None:
        sut = EntityAsReferencePorter()
        loaded = sut.load({
            "type": DummyEntityOne.definition.id,
            "id": "my-first-entity",
        })
        assert loaded.type == DummyEntityOne.definition.id
        assert loaded.id == "my-first-entity"

    def test_dump(self) -> None:
        sut = EntityAsReferencePorter()
        assert sut.dump(DummyEntityOne(id="my-first-entity")) == {
            "type": DummyEntityOne.definition.id,
            "id": "my-first-entity",
        }
