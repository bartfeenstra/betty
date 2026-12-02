"""
Jobs to load demo ancestry data.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.associations.to_one",
    "betty.date",
    "betty.dirs",
    "betty.entities.citation",
    "betty.entities.enclosure",
    "betty.entities.event",
    "betty.entities.file",
    "betty.entities.file_reference",
    "betty.entities.link",
    "betty.entities.note",
    "betty.entities.person",
    "betty.entities.person_name",
    "betty.entities.place",
    "betty.entities.place_name",
    "betty.entities.presence",
    "betty.entities.source",
    "betty.event_types.birth",
    "betty.event_types.death",
    "betty.event_types.marriage",
    "betty.genders.man",
    "betty.genders.woman",
    "betty.localizables.gettext",
    "betty.media_types",
    "betty.place_types.country",
    "betty.place_types.municipality",
    "betty.place_types.province",
    "betty.place_types.village",
    "betty.roles.subject",
    "random",
}

from random import choice
from typing import TYPE_CHECKING, final, override

from betty.associations.to_one import Placeholder
from betty.date import Date, DateRange
from betty.dirs import builtin_asset_directory
from betty.entities.citation import Citation
from betty.entities.enclosure import Enclosure
from betty.entities.event import Event
from betty.entities.file import File
from betty.entities.file_reference import FileReference
from betty.entities.link import Link
from betty.entities.note import Note
from betty.entities.person import Person
from betty.entities.person_name import PersonName
from betty.entities.place import Place
from betty.entities.place_name import PlaceName
from betty.entities.presence import Presence
from betty.entities.source import Source
from betty.event_types.birth import Birth
from betty.event_types.death import Death
from betty.event_types.marriage import Marriage
from betty.genders.man import Man
from betty.genders.woman import Woman
from betty.job import Job
from betty.localizables.gettext import _, pgettext
from betty.media_types import svg
from betty.place_types.country import Country
from betty.place_types.municipality import Municipality
from betty.place_types.province import Province
from betty.place_types.village import Village
from betty.roles.subject import Subject

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from betty.copyright_notice import CopyrightNotice
    from betty.job.scheduler import Scheduler
    from betty.license import License
    from betty.machine_name import MachineName
    from betty.project import Project


@final
class LoadDemoAncestry(Job):
    """
    Load the demonstration data into an ancestry.
    """

    def __init__(
        self,
        *,
        project: Project,
        streetmix_copyright_notice: CopyrightNotice,
        streetmix_license: License,
    ):
        super().__init__("demo:load-ancestry")
        self._project = project
        self._streetmix_copyright_notice = streetmix_copyright_notice
        self._streetmix_license = streetmix_license

    @override
    async def do(self, scheduler: Scheduler, /) -> None:
        (
            streetmix_files_per_gender,
            fallback_streetmix_files,
        ) = await self._load_streetmix_images()

        def _streetmix_image(person: Person) -> None:
            if person.files:
                return

            try:
                streetmix_files = streetmix_files_per_gender[
                    person.gender.definition.id if person.gender else None
                ]
            except KeyError:
                streetmix_files = fallback_streetmix_files
            streetmix_file = choice(streetmix_files)
            self._project.ancestry.add(FileReference(person, streetmix_file))

        bart_feenstra = Person(
            id="betty-demo-bart-feenstra",
            gender=Man(),
            names=[
                PersonName(
                    individual="Bart", affiliation="Feenstra", person=Placeholder
                )
            ],
        )
        _streetmix_image(bart_feenstra)
        self._project.ancestry.add(bart_feenstra)

        netherlands = Place(
            id="betty-demo-netherlands",
            names=[
                PlaceName(_("Netherlands")),
            ],
            links=[Link("https://en.wikipedia.org/wiki/Netherlands")],
            place_type=Country(),
        )
        self._project.ancestry.add(netherlands)

        north_holland = Place(
            id="betty-demo-north-holland",
            names=[
                PlaceName(_("North Holland")),
            ],
            links=[
                Link("https://en.wikipedia.org/wiki/North_Holland"),
                Link("https://www.noord-holland.nl/"),
            ],
            place_type=Province(),
        )
        self._project.ancestry.add(
            Enclosure(encloses=north_holland, enclosed_by=netherlands)
        )
        self._project.ancestry.add(north_holland)

        amsterdam_note = Note(
            _(
                "Did you know that while Amsterdam is the country's official capital, The Hague is the Netherlands' administrative center and seat of government?"
            )
        )

        amsterdam = Place(
            id="betty-demo-amsterdam",
            names=[
                PlaceName(_("Amsterdam")),
            ],
            links=[
                Link("https://nl.wikipedia.org/wiki/Amsterdam"),
                Link("https://www.amsterdam.nl/"),
            ],
            notes=[amsterdam_note],
            place_type=Municipality(),
        )
        self._project.ancestry.add(
            Enclosure(encloses=amsterdam, enclosed_by=north_holland)
        )
        self._project.ancestry.add(amsterdam)

        ilpendam = Place(
            id="betty-demo-ilpendam",
            names=[
                PlaceName(_("Ilpendam")),
            ],
            links=[Link("https://nl.wikipedia.org/wiki/Ilpendam")],
            place_type=Village(),
        )
        self._project.ancestry.add(
            Enclosure(encloses=ilpendam, enclosed_by=north_holland)
        )
        self._project.ancestry.add(ilpendam)

        testimonies = Source(id="betty-demo-testimonies", name=_("Testimonies"))
        self._project.ancestry.add(testimonies)

        cite_testimonies_bart_feenstra = Citation(
            id="betty-demo-testimony-bart-feenstra",
            source=testimonies,
            location="Bart Feenstra",
            links=[
                Link(
                    "betty-entity://person/betty-demo-bart-feenstra",
                    label=bart_feenstra.label,
                )
            ],
        )
        self._project.ancestry.add(cite_testimonies_bart_feenstra)

        noord_hollands_archief = Source(
            id="betty-demo-noord-hollands-archief",
            name=pgettext(
                "original:nl-NL:Noord-Hollands Archief", "North Holland Archives"
            ),
            links=[Link("https://noord-hollandsarchief.nl/")],
        )
        self._project.ancestry.add(noord_hollands_archief)

        civil_registry_amsterdam = Source(
            id="betty-demo-civil-registry-of-amsterdam",
            name=pgettext(
                "original:nl-NL:Bevolkingsregister Amsterdam",
                "Civil Registry of Amsterdam",
            ),
            author=pgettext(
                "original:nl-NL:Gemeente Amsterdam", "Municipality of Amsterdam"
            ),
            publisher=pgettext(
                "original:nl-NL:Gemeente Amsterdam", "Municipality of Amsterdam"
            ),
            contained_by=noord_hollands_archief,
        )
        self._project.ancestry.add(civil_registry_amsterdam)

        david_marinus_lankester = Person(
            id="betty-demo-david-marinus-lankester", gender=Man()
        )
        _streetmix_image(david_marinus_lankester)
        self._project.ancestry.add(
            PersonName(
                person=david_marinus_lankester,
                individual="David Marinus",
                affiliation="Lankester",
            ),
            david_marinus_lankester,
        )

        geertruida_van_ling = Person(
            id="betty-demo-geertruida-van-ling", gender=Woman()
        )
        _streetmix_image(geertruida_van_ling)
        self._project.ancestry.add(
            PersonName(
                person=geertruida_van_ling,
                individual="Geertruida",
                affiliation="Van Ling",
            ),
            geertruida_van_ling,
        )

        marriage_of_dirk_jacobus_lankester_and_jannigje_palsen = Event(
            id="betty-demo-marriage-of-dirk-jacobus-lankester-and-jannigje-palsen",
            event_type=Marriage(),
            date=Date(1922, 7, 4),
            place=ilpendam,
        )
        self._project.ancestry.add(
            marriage_of_dirk_jacobus_lankester_and_jannigje_palsen
        )

        birth_of_dirk_jacobus_lankester = Event(
            id="betty-demo-birth-of-dirk-jacobus-lankester",
            event_type=Birth(),
            date=Date(1897, 8, 25),
            place=amsterdam,
        )
        self._project.ancestry.add(birth_of_dirk_jacobus_lankester)

        death_of_dirk_jacobus_lankester = Event(
            id="betty-demo-death-of-dirk-jacobus-lankester",
            event_type=Death(),
            date=Date(1986, 8, 18),
            place=amsterdam,
        )
        self._project.ancestry.add(death_of_dirk_jacobus_lankester)

        dirk_jacobus_lankester = Person(
            id="betty-demo-dirk-jacobus-lankester",
            gender=Man(),
            parents=[david_marinus_lankester, geertruida_van_ling],
        )
        _streetmix_image(dirk_jacobus_lankester)
        self._project.ancestry.add(
            PersonName(
                person=dirk_jacobus_lankester,
                individual="Dirk Jacobus",
                affiliation="Lankester",
            ),
            Presence(
                dirk_jacobus_lankester, Subject(), birth_of_dirk_jacobus_lankester
            ),
            Presence(
                dirk_jacobus_lankester, Subject(), death_of_dirk_jacobus_lankester
            ),
            Presence(
                dirk_jacobus_lankester,
                Subject(),
                marriage_of_dirk_jacobus_lankester_and_jannigje_palsen,
            ),
        )
        self._project.ancestry.add(dirk_jacobus_lankester)

        birth_of_marinus_david_lankester = Event(
            id="betty-demo-birth-of-marinus-david",
            event_type=Birth(),
            date=DateRange(
                Date(1874, 1, 15),
                Date(1874, 3, 21),
                start_is_boundary=True,
                end_is_boundary=True,
            ),
            place=amsterdam,
        )
        self._project.ancestry.add(birth_of_marinus_david_lankester)

        death_of_marinus_david_lankester = Event(
            id="betty-demo-death-of-marinus-david",
            event_type=Death(),
            date=Date(1971),
            place=amsterdam,
        )
        self._project.ancestry.add(death_of_marinus_david_lankester)

        marinus_david_lankester = Person(
            id="betty-demo-marinus-david-lankester",
            gender=Man(),
            parents=[david_marinus_lankester, geertruida_van_ling],
        )
        _streetmix_image(marinus_david_lankester)
        self._project.ancestry.add(
            PersonName(
                person=marinus_david_lankester,
                individual="Marinus David",
                affiliation="Lankester",
            ),
            Presence(
                marinus_david_lankester, Subject(), birth_of_marinus_david_lankester
            ),
            Presence(
                marinus_david_lankester, Subject(), death_of_marinus_david_lankester
            ),
        )
        self._project.ancestry.add(marinus_david_lankester)

        birth_of_jacoba_gesina_lankester = Event(
            id="betty-demo-birth-of-jacoba-gesina",
            event_type=Birth(),
            date=Date(1900, 3, 14),
            place=amsterdam,
        )
        self._project.ancestry.add(birth_of_jacoba_gesina_lankester)

        jacoba_gesina_lankester = Person(
            id="betty-demo-jacoba-gesina-lankester",
            gender=Woman(),
            parents=[david_marinus_lankester, geertruida_van_ling],
        )
        _streetmix_image(jacoba_gesina_lankester)
        self._project.ancestry.add(
            PersonName(
                person=jacoba_gesina_lankester,
                individual="Jacoba Gesina",
                affiliation="Lankester",
            ),
            Presence(
                jacoba_gesina_lankester, Subject(), birth_of_jacoba_gesina_lankester
            ),
        )
        self._project.ancestry.add(jacoba_gesina_lankester)

        jannigje_palsen = Person(id="betty-demo-jannigje-palsen", gender=Woman())
        _streetmix_image(jannigje_palsen)
        self._project.ancestry.add(
            PersonName(
                person=jannigje_palsen,
                individual="Jannigje",
                affiliation="Palsen",
            ),
            Presence(
                jannigje_palsen,
                Subject(),
                marriage_of_dirk_jacobus_lankester_and_jannigje_palsen,
            ),
            jannigje_palsen,
        )

        marriage_of_johan_de_boer_and_liberta_lankester = Event(
            id="betty-demo-marriage-of-johan-de-boer-and-liberta-lankester",
            event_type=Marriage(),
            date=Date(1953, 6, 19),
            place=amsterdam,
        )
        self._project.ancestry.add(marriage_of_johan_de_boer_and_liberta_lankester)

        cite_birth_of_liberta_lankester_from_civil_registry_amsterdam = Citation(
            id="betty-demo-birth-of-liberta-lankester-from-civil-registry-of-amsterdam",
            source=civil_registry_amsterdam,
            location=_("Amsterdam"),
            date=DateRange(None, Date(2000, 1, 1), end_is_boundary=True),
        )
        self._project.ancestry.add(
            cite_birth_of_liberta_lankester_from_civil_registry_amsterdam
        )

        birth_of_liberta_lankester = Event(
            id="betty-demo-birth-of-liberta-lankester",
            event_type=Birth(),
            date=Date(1929, 12, 22),
            place=amsterdam,
            citations=[cite_birth_of_liberta_lankester_from_civil_registry_amsterdam],
        )
        self._project.ancestry.add(birth_of_liberta_lankester)

        death_of_liberta_lankester = Event(
            id="betty-demo-death-of-liberta-lankester",
            event_type=Death(),
            date=Date(2015, 1, 17),
            place=amsterdam,
            citations=[cite_testimonies_bart_feenstra],
        )
        self._project.ancestry.add(death_of_liberta_lankester)

        liberta_lankester_note = Note(
            _('Did you know that Liberta "Betty" Lankester is Betty\'s namesake?')
        )

        liberta_lankester = Person(
            id="betty-demo-liberta-lankester",
            gender=Woman(),
            parents=[dirk_jacobus_lankester, jannigje_palsen],
            notes=[liberta_lankester_note],
        )
        _streetmix_image(liberta_lankester)
        self._project.ancestry.add(
            PersonName(
                person=liberta_lankester,
                individual="Liberta",
                affiliation="Lankester",
            ),
            PersonName(
                person=liberta_lankester,
                individual="Betty",
                citations=[cite_testimonies_bart_feenstra],
            ),
            Presence(liberta_lankester, Subject(), birth_of_liberta_lankester),
            Presence(liberta_lankester, Subject(), death_of_liberta_lankester),
            Presence(
                liberta_lankester,
                Subject(),
                marriage_of_johan_de_boer_and_liberta_lankester,
            ),
        )
        self._project.ancestry.add(liberta_lankester)

        birth_of_johan_de_boer = Event(
            id="betty-demo-birth-of-johan-de-boer",
            event_type=Birth(),
            date=Date(1930, 6, 20),
            place=amsterdam,
        )
        self._project.ancestry.add(birth_of_johan_de_boer)

        death_of_johan_de_boer = Event(
            id="betty-demo-death-of-johan-de-boer",
            event_type=Death(),
            date=Date(1999, 3, 10),
            place=amsterdam,
            citations=[cite_testimonies_bart_feenstra],
        )
        self._project.ancestry.add(death_of_johan_de_boer)

        johan_de_boer = Person(id="betty-demo-johan-de-boer", gender=Man())
        _streetmix_image(johan_de_boer)
        self._project.ancestry.add(
            PersonName(
                person=johan_de_boer,
                individual="Johan",
                affiliation="De Boer",
            ),
            PersonName(
                person=johan_de_boer,
                individual="Hans",
            ),
            Presence(johan_de_boer, Subject(), birth_of_johan_de_boer),
            Presence(johan_de_boer, Subject(), death_of_johan_de_boer),
            Presence(
                johan_de_boer,
                Subject(),
                marriage_of_johan_de_boer_and_liberta_lankester,
            ),
            johan_de_boer,
        )

        parent_of_bart_feenstra_child_of_liberta_lankester = Person(
            id="betty-demo-parent-of-bart-feenstra-child-of-liberta-lankester",
            parents=[johan_de_boer, liberta_lankester],
        )
        _streetmix_image(parent_of_bart_feenstra_child_of_liberta_lankester)
        for localizer in await self._project.public_localizers:
            self._project.ancestry.add(
                PersonName(
                    person=parent_of_bart_feenstra_child_of_liberta_lankester,
                    individual=_("Bart's parent").localize(localizer),
                )
            )
        self._project.ancestry.add(parent_of_bart_feenstra_child_of_liberta_lankester)

        birth_of_bart_feenstra = Event(
            id="betty-demo-birth-of-bart-feenstra",
            event_type=Birth(),
            date=DateRange(Date(1970, 1, 1), start_is_boundary=True),
            place=netherlands,
            citations=[cite_testimonies_bart_feenstra],
            description=_(
                "The 'birth of the author', so to speak.",
            ),
        )
        self._project.ancestry.add(birth_of_johan_de_boer)

        bart_feenstra.parents.add(parent_of_bart_feenstra_child_of_liberta_lankester)
        Presence(bart_feenstra, Subject(), birth_of_bart_feenstra)

    async def _load_streetmix_images(
        self,
    ) -> tuple[Mapping[MachineName | None, Sequence[File]], Sequence[File]]:
        streetmix_image_directory = builtin_asset_directory / "vendor" / "streetmix"
        masculine: Sequence[File] = []
        feminine: Sequence[File] = []
        androgynous: Sequence[File] = []
        file_names = [
            ("johnny-01.svg", masculine),
            ("johnny-02.svg", masculine),
            ("junebug-01.svg", feminine),
            ("junebug-02.svg", feminine),
            ("people-01.svg", feminine),
            ("people-02.svg", androgynous),
            ("people-06.svg", androgynous),
            ("people-07.svg", feminine),
            ("people-08.svg", feminine),
            ("people-09.svg", androgynous),
            ("people-11.svg", masculine),
            ("people-13.svg", feminine),
            ("people-14.svg", masculine),
            ("people-15.svg", masculine),
            ("people-16.svg", androgynous),
            ("people-17.svg", feminine),
            ("people-18.svg", feminine),
            ("people-19.svg", feminine),
            ("people-23.svg", feminine),
            ("people-24.svg", androgynous),
            ("people-31.svg", masculine),
        ]
        for file_name, appearance in file_names:
            file = File(
                streetmix_image_directory / file_name,
                id=f"streetmix-{file_name.replace('.', '-')}",
                media_type=svg,
                copyright_notice=self._streetmix_copyright_notice,
                license=self._streetmix_license,
            )
            appearance.append(file)
            self._project.ancestry.add(file)

        return {
            Woman.definition.id: feminine + androgynous,
            Man.definition.id: masculine + androgynous,
        }, androgynous
