__lazy_modules__ = {
    "betty.content_builders.raspberry_mint_entity_card",
    "betty.datas.entity_reference",
    "betty.document",
    "betty.entities.person",
    "betty.test_utils.conftest",
}

from betty.content_builders.raspberry_mint_entity_card import EntityCard
from betty.datas.entity_reference import EntityReference
from betty.document import Document
from betty.entities.person import Person
from betty.test_utils.conftest import NewIsolatedProject


class TestEntityCard:
    async def test_build_template(
        self, new_isolated_project: NewIsolatedProject
    ) -> None:
        async with (
            new_isolated_project(support=[EntityCard]) as project,
            project,
        ):
            entity = Person(id="my-first-entity")
            project.ancestry.add(entity)
            sut = await EntityCard.new(
                project, EntityReference(entity.definition, entity.id)
            )

            provided_content = await sut.build(document=Document())
        assert provided_content is not None
        assert entity.id in provided_content
