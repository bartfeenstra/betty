__lazy_modules__ = {
    "betty.datas.aggregate.record",
    "betty.datas.aggregate.record.mapping",
    "betty.datas.str",
    "betty.operator",
}

from betty.datas.aggregate.record import FieldDefinition
from betty.datas.aggregate.record.mapping import TypedMappingDefinition
from betty.datas.str import StrDefinition
from betty.operator import Key


class TestTypedMappingDefinition:
    def test_load(self) -> None:
        field_name = "my_first_element"
        sut = TypedMappingDefinition[dict[str, str]](
            cls=dict,
            label="-",
            fields={
                Key(field_name): FieldDefinition(StrDefinition(label="-")),
            },
        )
        value = "Hello, world!"
        data = sut.porter.load({field_name: value})
        assert data["my_first_element"] == value

    def test_load__with_factory(self) -> None:
        field_name = "my_first_element"

        class FactoryDict(dict[str, str]):
            pass

        sut = TypedMappingDefinition[dict[str, str]](
            label="-",
            fields={
                Key(field_name): FieldDefinition(StrDefinition(label="-")),
            },
            manufacturer=FactoryDict,
        )
        assert isinstance(sut.porter.load({field_name: "Hello, world!"}), FactoryDict)

    def test_dump(self) -> None:
        field_name = "my_first_element"
        sut = TypedMappingDefinition[dict[str, str]](
            label="-",
            fields={
                Key(field_name): FieldDefinition(StrDefinition(label="-")),
            },
        )
        value = "Hello, world!"
        data = {field_name: value}
        assert sut.porter.dump(data) == {field_name: value}
