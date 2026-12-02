"""
Integrate Betty with `Gramps <https://gramps-project.org>`_.
"""

from __future__ import annotations

__lazy_modules__ = {
    "betty.datas.aggregate.collection.mapping",
    "betty.definition.cls",
    "betty.exception",
    "betty.jobs.load_gramps_ancestry",
    "betty.localizables.markup",
    "betty.pathlib",
    "betty.plugin",
    "betty.plugin.factory",
    "collections.abc",
}

from collections.abc import Mapping, MutableMapping
from operator import not_
from typing import TYPE_CHECKING, Self, final, override

from betty.attrs.owner import CollectionOwnerAttr, OwnerAttr
from betty.attrs.path import new_path_attr
from betty.classtools.init import Init
from betty.collections.mapping.dict import Dict, empty_frozen_dict
from betty.datas.aggregate.collection.list import ListDefinition
from betty.datas.aggregate.collection.mapping import MappingDefinition
from betty.datas.aggregate.record import FieldDefinition
from betty.datas.aggregate.record.object import Object, ObjectDefinition
from betty.datas.str import StrDefinition
from betty.definition.cls import ClsDefinition
from betty.event_type import EventTypeManufacturer, ResolvableEventTypeManufacturer
from betty.exception import HumanFacingException
from betty.factory import DataManufacturable, Manufacturable
from betty.freezers.attr import AttrFreezable
from betty.gramps import (
    GrampsLoader,
    default_event_type_mapping,
    default_place_type_mapping,
    default_role_mapping,
)
from betty.jobs.load_gramps_ancestry import LoadGrampsAncestry
from betty.load import Loader, LoaderDefinition
from betty.localizables.gettext import _
from betty.localizables.markup import Quote
from betty.pathlib import resolve_path
from betty.place_type import PlaceTypeManufacturer, ResolvablePlaceTypeManufacturer
from betty.plugin import PluginDefinition
from betty.plugin.factory import PluginManufacturer, ResolvablePluginManufacturer
from betty.porters.omit_field import OmitFieldPorter
from betty.project import Project
from betty.role import ResolvableRoleManufacturer, RoleManufacturer
from betty.sample import Sample, Size

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ty_extensions import Intersection

    from betty.attrs.common import CommonAttr
    from betty.job.scheduler import Scheduler
    from betty.localizer import AnyLocalizable
    from betty.pathlib import StrPath


def _new_plugin_mapping_attr[
    DefinitionT: Intersection[PluginDefinition, ClsDefinition],
    PluginManufacturerT: PluginManufacturer,
](
    manufacturer: type[PluginManufacturerT],
    gramps_label: AnyLocalizable,
    default: Mapping[
        str, ResolvablePluginManufacturer[DefinitionT, PluginManufacturerT] | None
    ],
) -> CommonAttr[
    Init,
    MutableMapping[str, PluginManufacturerT | None],
    Mapping[str, ResolvablePluginManufacturer[DefinitionT, PluginManufacturerT] | None],
]:
    return CollectionOwnerAttr[
        Init,
        MutableMapping[str, PluginManufacturerT | None],
        Mapping[
            str, ResolvablePluginManufacturer[DefinitionT, PluginManufacturerT] | None
        ],
        MappingDefinition,
    ](
        FieldDefinition(
            MappingDefinition(
                manufacturer=lambda values: Dict[
                    str,
                    str,
                    PluginManufacturerT,
                    ResolvablePluginManufacturer[DefinitionT, PluginManufacturerT],
                ](values or {}, value=manufacturer.resolve),
                key=StrDefinition(label=gramps_label),
                value=manufacturer,
                label=manufacturer.definition.plugin_type.definition.label_plural,
            ),
            optional=True,
        )  # ty: ignore[invalid-argument-type]
    ).default(
        lambda: {
            key: None if value is None else manufacturer.resolve(value)
            for key, value in default.items()
        }
    )


@final
@ObjectDefinition(
    label=_("Family tree"),
    samples=(
        Sample(
            lambda: FamilyTree(name="my-gramps-family-tree"),
            label="Minimal",
            size=Size.MINIMAL,
        )
    ),
)
class FamilyTree(Object, AttrFreezable):
    """
    A Gramps family tree.

    .. data:: betty.loaders.gramps:FamilyTree
    """

    event_types = _new_plugin_mapping_attr(
        EventTypeManufacturer, _("Gramps event type"), default_event_type_mapping
    )
    """
    How to map event types.
    """

    file = new_path_attr(label=_("File")).optional
    """
    The path to a Gramps family tree file.
    """

    name = OwnerAttr(StrDefinition(label=_("Name"))).optional
    """
    The family tree's name in Gramps.
    """

    place_types = _new_plugin_mapping_attr(
        PlaceTypeManufacturer, _("Gramps place type"), default_place_type_mapping
    )
    """
    How to map place types.
    """

    roles = _new_plugin_mapping_attr(
        RoleManufacturer, _("Gramps role"), default_role_mapping
    )
    """
    How to map presence roles.
    """

    def __init__(
        self,
        file: StrPath | None = None,
        name: str | None = None,
        event_types: Mapping[str, ResolvableEventTypeManufacturer] = empty_frozen_dict,
        place_types: Mapping[str, ResolvablePlaceTypeManufacturer] = empty_frozen_dict,
        roles: Mapping[str, ResolvableRoleManufacturer] = empty_frozen_dict,
    ):
        super().__init__()
        if file is not None:
            self.file = resolve_path(file)
        self.name = name
        self.source  # noqa: B018
        if event_types is not None:
            self.event_types.update(event_types)  # ty:ignore[no-matching-overload]
        if place_types is not None:
            self.place_types.update(place_types)  # ty:ignore[no-matching-overload]
        if roles is not None:
            self.roles.update(roles)  # ty:ignore[no-matching-overload]

    @property
    def source(self) -> Path | str:
        """
        The family tree's source.

        This is either the name of a family tree in Gramps, or the path to a Gramps family tree file.
        """
        if self.file is not None:
            return self.file
        if self.name is not None:
            return self.name
        raise HumanFacingException(
            _("Family tree configuration must either have a {file} or a {name}").format(
                file=Quote("file"), name=Quote("name")
            )
        )


class _GrampsConfig(Init):
    family_trees = CollectionOwnerAttr(
        FieldDefinition(
            ListDefinition(value=FamilyTree, label=_("Family trees")),
            optional=True,
            porter=OmitFieldPorter.new(not_),
        )
    )
    """
    The Gramps family trees to load.
    """

    executable = new_path_attr(label=_("Executable")).optional
    """
    The path to a specific Gramps executable.

    Leave ``None`` to use Gramps from the PATH.
    """


@final
@ObjectDefinition(
    label=_("Gramps configuration"),
    samples=(
        Sample(lambda: GrampsConfig(), label="Minimal", size=Size.MINIMAL),
        Sample(
            lambda: GrampsConfig(executable="gramps.exe"),
            label="A custom Gramps executable",
        ),
        Sample(
            lambda: GrampsConfig(family_trees=[FamilyTree(file="./gramps.gpkg")]),
            label="Load a family tree from a file",
        ),
        Sample(
            lambda: GrampsConfig(family_trees=[FamilyTree(name="my-family-tree")]),
            label="Load a family tree by its name directly from Gramps",
        ),
        Sample(
            lambda: GrampsConfig(
                family_trees=[
                    FamilyTree(
                        name="my-family-tree",
                        event_types={"GrampsEventType": "betty-event-type"},
                    ),
                ]
            ),
            label="Map a Gramps event type to a Betty event type",
        ),
        Sample(
            lambda: GrampsConfig(
                family_trees=[
                    FamilyTree(
                        name="my-family-tree",
                        place_types={"GrampsPlaceType": "betty-place-type"},
                    ),
                ]
            ),
            label="Map a Gramps place type to a Betty place type",
        ),
        Sample(
            lambda: GrampsConfig(
                family_trees=[
                    FamilyTree(
                        name="my-family-tree",
                        event_types={"GrampsRole": "betty-role"},
                    ),
                ]
            ),
            label="Map a Gramps role to a Betty role",
        ),
    ),
)
class GrampsConfig(_GrampsConfig, Object, AttrFreezable):
    """
    Configuration for the :py:class:`betty.loaders.gramps.Gramps` extension.

    .. data:: betty.loaders.gramps:GrampsConfig
    """

    def __init__(
        self,
        *,
        family_trees: Iterable[FamilyTree] = (),
        executable: StrPath | None = None,
    ):
        super().__init__()
        self.family_trees = family_trees
        self.executable = executable


@final
@LoaderDefinition(
    "gramps",
    label="Gramps",
    description=_("Load Gramps family trees."),
)
class Gramps(_GrampsConfig, DataManufacturable[GrampsConfig], Manufacturable, Loader):
    """
    .. plugin:: loader:gramps.

    Attributes
    ----------
    Gramps allows arbitrary attributes to be added to some of its data types. Betty can parse these to load additional
    information. Each of Betty's Gramps attributes follows the same structure: ``betty:...`` (to load the attribute for any
    Betty project) or ``betty-MyProject:..`` (to load an attribute for the Betty project with machine name ``MyProject``),
    where ``...`` is the name that identifies the attribute's meaning. For the 'privacy` attribute, the Gramps attribute's full
    name would be ``betty:privacy`` or ``betty-MyProject:privacy``.

    Privacy
    ^^^^^^^

    Gramps has limited built-in support for people's privacy. To fully control privacy for people, as well as events, files,
    sources, and citations, add a ``betty:privacy`` attribute to any of these types, with a value of ``private`` to explicitly
    declare the data always private or ``public`` to declare the data always public. Any other value will leave the privacy
    undecided, as well as person records marked public using Gramps' built-in privacy selector. In such cases, the
    ``privatizer`` extension may decide if the data is public or private.

    Gender
    ^^^^^^
    To set a person's gender to a gender that is available in Betty, but not in Gramps, add a ``betty:gender`` attribute,
    whose value is the ID of the :py:class:`gender plugin <betty.gender.GenderDefinition>` you want to use.

    Event names
    ^^^^^^^^^^^
    Event names can be set using ``betty:name``. Values are :ref:`static translations <gramps-attributes-static-translations>`.

    Links
    ^^^^^

    Gramps has limited built-in support to add links to entities. For those Gramps entities that support attributes,
    you may add links using those:

    .. list-table:: Link attributes
       :header-rows: 1

       * - Name
         - Required/optional
         - Description
       * - ``betty:link-LINKNAME:url``
         - **required**
         - The URL the link targets. This may contain :ref:`static translations <gramps-attributes-static-translations>`.
       * - ``betty:link-LINKNAME:description``
         - optional
         - A human-friendly longer link description. This may contain :ref:`static translations <gramps-attributes-static-translations>`.
       * - ``betty:link-LINKNAME:label``
         - optional
         - A human-friendly short link label. This may contain :ref:`static translations <gramps-attributes-static-translations>`.
       * - ``betty:link-LINKNAME:media_type``
         - optional
         - An `IANA media type <https://www.iana.org/assignments/media-types/media-types.xhtml>`_.
       * - ``betty:link-LINKNAME:relationship``
         - optional
         - An `IANA link relationship <https://www.iana.org/assignments/link-relations/link-relations.xhtml>`_.

    Where ``LINKNAME`` may be any value of your choosing, but must be unique per link. For example, where ``LINKNAME`` is ``cheese``:

    .. list-table::

       * - ``betty:link-cheese:url``
         - ``https://en.wikipedia.org/wiki/Cheese``
       * - ``betty:link-cheese:label``
         - ``Learn about cheese``
       * - ``betty:link-cheese:description``
         - ``Read the Wikipedia article about cheese``

    .. _gramps-attributes-static-translations:

    Static translations
    ^^^^^^^^^^^^^^^^^^^
    Static translations are not attributes on their own per se, but they are used by other attributes, such as links.

    If another attribute defines itself as containing static translations, that means you may add multiple variants of the
    attribute, each with a translation for a different locale.

    For example, given a translatable attribute called ``betty:my-text``, you may add an actual attribute ``betty:my-text``
    with any translation for a locale which Betty will consider *undetermined*. You may also add any number of
    ``betty:my-text:LOCALE`` attributes, where ``LOCALE`` is an `IETF BCP 47 <https://tools.ietf.org/html/bcp47>`_ language
    tag, and the value is the translation for that specific locale/language.

    Dates
    -----

    For unknown date parts, set those to all zeroes and Betty will ignore them. For instance, ``0000-12-31`` will be parsed as
    "December 31", and ``1970-01-00`` as "January, 1970".

    Event types
    -----------

    Betty supports the following Gramps event types without any additional configuration:

    .. list-table:: Event types
       :align: left
       :header-rows: 1

       * - Gramps event type
         - Betty event type
       * - ``Adopted``
         - ``adoption``
       * - ``Adult Christening``
         - ``baptism``
       * - ``Baptism``
         - ``baptism``
       * - ``Bar Mitzvah``
         - ``bar-mitzvah``
       * - ``Bat Mitzvah``
         - ``bat-mitzvah``
       * - ``Birth``
         - ``birth``
       * - ``Burial``
         - ``burial``
       * - ``Christening``
         - ``baptism``
       * - ``Confirmation``
         - ``confirmation``
       * - ``Cremation``
         - ``cremation``
       * - ``Death``
         - ``death``
       * - ``Divorce``
         - ``divorce``
       * - ``Divorce Filing``
         - ``divorce-announcement``
       * - ``Emigration``
         - ``emigration``
       * - ``Engagement``
         - ``engagement``
       * - ``Immigration``
         - ``immigration``
       * - ``Marriage``
         - ``marriage``
       * - ``Marriage Banns``
         - ``marriage-announcement``
       * - ``Occupation``
         - ``occupation``
       * - ``Residence``
         - ``residence``
       * - ``Retirement``
         - ``retirement``
       * - ``Will``
         - ``will``

    Genders
    -------

    Betty maps Gramps genders as follows:

    .. list-table:: Genders
       :align: left
       :header-rows: 1

       * - Gramps gender
         - Betty gender
       * - ``F``
         - ``woman``
       * - ``M``
         - ``man``
       * - ``U``
         - ``unknown``
       * - ``X``
         - ``non-binary``

    Place types
    -----------

    Betty supports the following Gramps place types without any additional configuration:

    .. list-table:: Place types
       :align: left
       :header-rows: 1

       * - Gramps place type
         - Betty place type
       * - ``Borough``
         - ``borough``
       * - ``Building``
         - ``building``
       * - ``City``
         - ``city``
       * - ``Country``
         - ``country``
       * - ``County``
         - ``county``
       * - ``Department``
         - ``department``
       * - ``District``
         - ``district``
       * - ``Farm``
         - ``farm``
       * - ``Hamlet``
         - ``hamlet``
       * - ``Locality``
         - ``locality``
       * - ``Municipality``
         - ``municipality``
       * - ``Neighborhood``
         - ``neighborhood``
       * - ``Number``
         - ``number``
       * - ``Parish``
         - ``parish``
       * - ``Province``
         - ``province``
       * - ``Region``
         - ``region``
       * - ``State``
         - ``state``
       * - ``Street``
         - ``street``
       * - ``Town``
         - ``town``
       * - ``Unknown``
         - ``Unknown``
       * - ``Village``
         - ``village``

    Roles
    -----

    Betty supports the following Gramps roles without any additional configuration:

    .. list-table:: Roles
       :align: left
       :header-rows: 1

       * - Gramps role
         - Betty role
       * - ``Aide``
         - ``attendee``
       * - ``Bride``
         - ``subject``
       * - ``Celebrant``
         - ``celebrant``
       * - ``Clergy``
         - ``celebrant``
       * - ``Family``
         - ``subject``
       * - ``Groom``
         - ``subject``
       * - ``Informant``
         - ``informant``
       * - ``Primary``
         - ``subject``
       * - ``Unknown``
         - ``unknown``
       * - ``Witness``
         - ``witness``

    Order & priority
    ----------------

    The order of lists of data, or the priority of individual bits of data, can be automatically determined by Betty in
    multiple different ways, such as by matching dates, or locales. When not enough details are available, or in case of
    ambiguity, the original order is preserved. If only a single item must be retrieved from the list, this will be the
    first item, optionally after sorting.

    For example, if a place has multiple names (which may be historical or translations), Betty may try to
    filter names by the given locale and date, and then indiscriminately pick the first one of the remaining names to
    display as the canonical name.

    Tips:

    - If you want one item to have priority over another, it should come before the other in a list (e.g. be higher up).
    - Items with more specific or complete data, such as locales or dates, should come before items with less specific or
      complete data. However, items without dates at all are considered current and not historical.
    - Unofficial names or nicknames, should generally be put at the end of lists.

    """

    def __init__(
        self,
        *,
        project: Project,
        attribute_prefix_key: str | None = None,
        executable: StrPath | None = None,
        family_trees: Iterable[FamilyTree] = (),
    ):
        super().__init__()
        self._project = project
        self._attribute_prefix_key = attribute_prefix_key
        self.executable = executable
        self.family_trees = family_trees

    @override
    @classmethod
    def new_data_cls(cls) -> type[GrampsConfig]:
        return GrampsConfig

    @override
    @Project.require
    @classmethod
    async def new(cls, project: Project, data: GrampsConfig | None = None, /) -> Self:
        return cls(
            project=project,
            executable=None if data is None else data.executable,
            family_trees=() if data is None else data.family_trees,
        )

    @override
    async def load(self, scheduler: Scheduler, /) -> None:
        await scheduler.add(*[
            LoadGrampsAncestry(
                loader=GrampsLoader(
                    self._project,
                    self._project.ancestry,
                    attribute_prefix_key=self._attribute_prefix_key,
                    event_type_mapping=family_tree.event_types,
                    place_type_mapping=family_tree.place_types,
                    role_mapping=family_tree.roles,
                    executable=self.executable,
                ),
                source=family_tree.source,
            )
            for family_tree in self.family_trees
        ])
