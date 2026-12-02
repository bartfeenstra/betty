__lazy_modules__ = {
    "betty.data",
    "betty.datas.aggregate.record",
    "betty.datas.aggregate.record.object",
    "betty.datas.bool",
    "betty.datas.str",
    "betty.operator",
}

from dataclasses import dataclass

from betty.data import Data
from betty.datas.aggregate.record import FieldDefinition
from betty.datas.aggregate.record.object import ObjectDefinition
from betty.datas.bool import BoolDefinition
from betty.datas.str import StrDefinition
from betty.operator import Attr


@dataclass(frozen=True)
class ObjectDefinitionTestObject:
    my_first_element: str


@dataclass(frozen=True)
class ObjectDefinitionTestFactoryObject(ObjectDefinitionTestObject):
    pass


class TestObjectDefinition:
    def test_load(self) -> None:
        field_name = "my_first_element"
        sut = ObjectDefinition[ObjectDefinitionTestObject](
            cls=ObjectDefinitionTestObject,
            label="-",
            fields={
                Attr(field_name): FieldDefinition(StrDefinition(label="-")),
            },
        )
        value = "Hello, world!"
        data = sut.porter.load({field_name: value})
        assert data.my_first_element == value

    def test_load__with_factory(self) -> None:
        field_name = "my_first_element"
        sut = ObjectDefinition[ObjectDefinitionTestObject](
            cls=ObjectDefinitionTestObject,
            label="-",
            fields={
                Attr(field_name): FieldDefinition(StrDefinition(label="-")),
            },
            manufacturer=ObjectDefinitionTestFactoryObject,
        )
        assert isinstance(
            sut.porter.load({"my_first_element": "Hello, world!"}),
            ObjectDefinitionTestFactoryObject,
        )

    def test_dump(self) -> None:
        field_name = "my_first_element"
        sut = ObjectDefinition[ObjectDefinitionTestObject](
            cls=ObjectDefinitionTestObject,
            label="-",
            fields={
                Attr(field_name): FieldDefinition(StrDefinition(label="-")),
            },
        )
        value = "Hello, world!"
        data = ObjectDefinitionTestObject(value)
        assert sut.porter.dump(data) == {field_name: value}

    def test__set_cls__without_attributes(self) -> None:
        @ObjectDefinition(label="-")
        class _Object(Data[ObjectDefinition]):
            pass

        data_object = _Object.definition
        assert isinstance(data_object, ObjectDefinition)
        assert not data_object.fields


class TestFieldDefinition:
    def test_data(self) -> None:
        data = BoolDefinition(label="-")
        sut = FieldDefinition(data)
        assert sut.data is data

    def test_label(self) -> None:
        label = "My First Label"
        sut = FieldDefinition(BoolDefinition(label="-"), label=label)
        assert sut.label == label

    def test_description(self) -> None:
        description = "My First Description"
        sut = FieldDefinition(BoolDefinition(label="-"), description=description)
        assert sut.description == description

    def test_optional(self) -> None:
        sut = FieldDefinition(BoolDefinition(label="-"), optional=True)
        assert sut.optional
