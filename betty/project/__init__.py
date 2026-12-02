"""
Provide the project API.

Projects are how people use Betty. A project is a workspace, starting out with the user's configuration,
and combining it with the resulting ancestry, allowing the user to perform tasks, such as generating a
site from the entire project.
"""

from __future__ import annotations

__lazy_modules__ = {
    "asyncio",
    "babel",
    "betty.about",
    "betty.app",
    "betty.asset",
    "betty.asset_directories",
    "betty.collections.catalog.dict",
    "betty.collections.sequence.list",
    "betty.dirs",
    "betty.entity.collection.pool",
    "betty.exception",
    "betty.gettext",
    "betty.hashid",
    "betty.licenses.all_rights_reserved",
    "betty.locale",
    "betty.localizer",
    "betty.pathlib",
    "betty.porters.fields",
    "betty.porters.keyed_mapping",
    "betty.privacy.privatizer",
    "betty.service",
    "betty.stores.file",
    "betty.stores.no_op",
    "collections",
    "shutil",
    "tempfile",
    "urllib.parse",
}

from asyncio import gather, to_thread
from collections import defaultdict
from contextlib import AsyncExitStack, asynccontextmanager
from operator import not_
from shutil import rmtree
from tempfile import mkdtemp
from typing import TYPE_CHECKING, Any, Final, Self, final
from urllib.parse import urlsplit

from babel import Locale

from betty.about import version_major
from betty.app import App
from betty.assertions.int import assert_int
from betty.assertions.url import assert_url
from betty.asset import AssetDirectoryDefinition
from betty.asset_directories import builtin
from betty.attr import HasAttrs
from betty.attrs.locale import new_locale_attr
from betty.attrs.localizable import new_localizable_attr
from betty.attrs.machine_name import new_machine_name_attr
from betty.attrs.owner import CollectionOwnerAttr, OwnerAttr
from betty.attrs.path import new_path_attr
from betty.attrs.plugin_definitions import new_plugin_definition_datas_attr
from betty.collection.sequence import MutableResolvableSequence
from betty.collections.catalog.dict import DictCatalog
from betty.collections.mapping.dict import empty_frozen_dict
from betty.collections.sequence.list import List
from betty.copyright_notice import (
    CopyrightNoticeDefinition,
    CopyrightNoticeManufacturer,
    ManufacturableCopyrightNotice,
    ResolvableCopyrightNoticeManufacturer,
)
from betty.data import Data, DataDefinition
from betty.datas.aggregate.collection.catalog import CatalogDefinition
from betty.datas.aggregate.collection.sequence import MutableSequenceDefinition
from betty.datas.aggregate.record import FieldDefinition
from betty.datas.aggregate.record.object import Object, ObjectDefinition
from betty.datas.bool import BoolDefinition
from betty.datas.int import IntDefinition
from betty.datas.plugin.definition.copyright_notice import (
    CopyrightNoticeDefinitionConfig,
)
from betty.datas.plugin.definition.event_type import EventTypeDefinitionConfig
from betty.datas.plugin.definition.gender import GenderDefinitionConfig
from betty.datas.plugin.definition.license import LicenseDefinitionConfig
from betty.datas.plugin.definition.place_type import PlaceTypeDefinitionConfig
from betty.datas.plugin.definition.role import RoleDefinitionConfig
from betty.datas.str import StrDefinition
from betty.definition.id import ResolvableId, resolve_id
from betty.dirs import builtin_asset_directory
from betty.document import Document, DocumentProviderDefinition
from betty.entity import EntityDefinition
from betty.entity.collection.pool import EntityPool
from betty.event_type import EventTypeDefinition
from betty.exception import HumanFacingException
from betty.freezers.attr import AttrFreezable
from betty.gender import GenderDefinition
from betty.gettext import TranslationsRepository
from betty.hashid import hashid
from betty.html.css import CssResourceDefinition
from betty.html.js import JsResourceDefinition
from betty.jinja.filter import JinjaFilterDefinition
from betty.jinja.test import JinjaTestDefinition
from betty.license import (
    LicenseDefinition,
    LicenseManufacturer,
    ManufacturableLicense,
    ResolvableLicenseManufacturer,
)
from betty.licenses.all_rights_reserved import AllRightsReserved
from betty.link import LinkDefinition
from betty.load import (
    EnricherDefinition,
    EnricherManufacturer,
    LoaderDefinition,
    LoaderManufacturer,
    ResolvableEnricherManufacturer,
    ResolvableLoaderManufacturer,
)
from betty.locale import (
    ResolvableLocale,
    default_locale,
    resolve_locale,
    to_language_tag,
)
from betty.localizables.gettext import _
from betty.localizables.markup import Quote
from betty.localizer import Localizer, LocalizerRepository
from betty.machine_name import MachineName, ResolvableMachineName
from betty.operator import Attr
from betty.pathlib import resolve_path
from betty.place_type import PlaceTypeDefinition
from betty.porters.fields import FieldsPorter
from betty.porters.keyed_mapping import KeyedMappingPorter
from betty.porters.omit_field import OmitFieldPorter
from betty.privacy.privatizer import Privatizer
from betty.render import RenderDispatcher, RendererDefinition
from betty.requirements.service_level import _ServiceLevelRequirementGetter
from betty.role import RoleDefinition
from betty.sample import Sample, Size
from betty.server import ServerDefinition
from betty.service import Service
from betty.service_provider import (
    ResolvableServiceProviderManufacturer,
    ServiceProviderDefinition,
    ServiceProviderManufacturer,
)
from betty.services.asset import HasAssets
from betty.services.plugin.definition.collection.catalog import PluginDefinitionsService
from betty.services.plugin.discovery import HasPluginDiscovery, PluginDiscoveries
from betty.services.plugin.instance.collection.catalog import PluginInstancesService
from betty.services.plugin.instance.single import PluginInstanceService
from betty.services.simple import service
from betty.stores.file import TransientBinaryFileStore, TransientPickledFileStore
from betty.stores.no_op import NoOpStore

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, Iterable, Sequence
    from pathlib import Path

    from betty.jinja import Environment
    from betty.localizer import AnyLocalizable
    from betty.media_type import ResolvableMediaType
    from betty.pathlib import StrPath
    from betty.services.plugin import SupportPlugins
    from betty.store import TransientStore
    from betty.url_generator import UrlGenerator


@final
@ObjectDefinition(
    label=_("Project locale"),
    porter=lambda definition: KeyedMappingPorter("locale", FieldsPorter(definition)),
    samples=(
        Sample(
            lambda: ProjectLocale(Locale("nl", "NL")),
            label="Minimal",
            size=Size.MINIMAL,
        ),
        Sample(
            lambda: ProjectLocale(Locale("nl", "NL"), alias="nl"),
            label="Full",
            size=Size.FULL,
        ),
    ),
)
class ProjectLocale(Object, AttrFreezable):
    """
    A locale to use for a project.

    .. data:: betty.project:ProjectLocale
    """

    locale = new_locale_attr()
    """
    The locale.
    """

    alias = OwnerAttr(StrDefinition(label=_("Alias"))).optional
    """
    A shorthand alias to use instead of the full language tag, such as when rendering URLs.
    """

    def __init__(self, /, locale: ResolvableLocale, *, alias: str | None = None):
        super().__init__()
        self.locale = locale
        if alias is not None and "/" in alias:
            raise HumanFacingException(_("Locale aliases must not contain slashes."))
        self.alias = alias
        self.slug: Final[str] = alias or to_language_tag(self.locale)
        """
        The URL slug.
        """


class _ProjectConfig(HasAttrs):
    author = new_localizable_attr(label=_("Author")).optional
    """
    The project's author.
    """

    clean_urls = OwnerAttr(
        BoolDefinition(
            label=_("Clean URLs"),
            description=_(
                "Whether to use clean URLs: {clean_example} instead of {unclean_example}."
            ).format(
                clean_example=Quote("/path"), unclean_example=Quote("/path/index.html")
            ),
        )
    ).default(lambda: False)
    """
    Whether to generate clean URLs such as ``/person/first-person`` instead of ``/person/first-person/index.html``.

    Generated artifacts will require a web server that supports this.
    """

    debug = OwnerAttr(
        BoolDefinition(
            label=_("Debugging mode"),
            description=_(
                "Whether to output more detailed logs and disable optimizations that make debugging harder."
            ),
        )
    ).default(lambda: False)
    """
    Whether to output more detailed logs and disable optimizations that make debugging harder.
    """

    default_lifetime_threshold: Final[int] = 123
    """
    The default age by which people are presumed dead.

    This is based on `Jeanne Louise Calment <https://www.guinnessworldrecords.com/world-records/oldest-person/>`_ who is
    the oldest verified person to ever have lived.
    """

    default_per_page: Final[int] = 50
    """
    The default number of items on list pages.
    """

    generate_entity_list_html = CollectionOwnerAttr(
        FieldDefinition(
            MutableSequenceDefinition[
                MutableResolvableSequence[MachineName, ResolvableId[EntityDefinition]],
                MachineName,
            ](
                label=_("Entity types to generate list HTML pages for"),
                value=MachineName,
                manufacturer=lambda values: List[
                    MachineName, ResolvableId[EntityDefinition]
                ](values or (), value=resolve_id),
            ),
            optional=True,
            porter=OmitFieldPorter.new(not_),
        )
    )
    """
    Which entity types to generate list HTML pages for.
    """

    lifetime_threshold = (
        OwnerAttr(
            IntDefinition(
                label=_("Lifetime threshold"),
                description=_(
                    "The number of years people are expected to live at most, e.g. after which they are presumed to have died."
                ),
            )
        )
        .setter(assert_int(minimum=1))
        .default(lambda: _ProjectConfig.default_lifetime_threshold)
    )
    """
    The lifetime threshold indicates when people are considered dead.

    This setting defaults to :py:const:`betty.project.default_lifetime_threshold`.

    The value is an integer expressing the age in years over which people are
    presumed to have died.
    """

    locales = CollectionOwnerAttr(
        FieldDefinition(
            CatalogDefinition(
                value=ProjectLocale,
                label=_("Locales"),
                order_dump=True,
                manufacturer=lambda values: DictCatalog(
                    lambda item: item.locale,
                    values or (),
                    key=resolve_locale,
                    value=lambda value: (
                        value
                        if isinstance(value, ProjectLocale)
                        else ProjectLocale(resolve_locale(value))
                    ),
                ),
            ),
            optional=True,
            porter=OmitFieldPorter.new(not_),
        )
    ).default(lambda: [default_locale])
    """
    The configured locales.
    """

    logo = new_path_attr(label=_("Logo")).default(
        lambda: builtin_asset_directory / "public" / "static" / "betty-512x512.png"
    )
    """
    The project logo.MachineName)
    """

    name = new_machine_name_attr().default(lambda _: MachineName())
    """
    The project's machine name.
    """

    per_page = (
        OwnerAttr(IntDefinition(label=_("Items per page")))
        .setter(assert_int(minimum=1))
        .default(lambda: _ProjectConfig.default_per_page)
    )
    """
    The number of items on list pages.
    """

    title = new_localizable_attr(label=_("Title"))
    """
    The human-readable project title.
    """

    url = OwnerAttr(
        StrDefinition(
            label=_("URL"),
            description=_(
                "The absolute, public URL at which the site will be published."
            ),
        )
    ).setter(assert_url())
    """
    The project's public URL.
    """

    @property
    def base_url(self) -> str:
        """
        The project's public URL's base URL.

        If the public URL is ``https://example.com``, the base URL is ``https://example.com``.
        If the public URL is ``https://example.com/my-ancestry-site``, the base URL is ``https://example.com``.
        If the public URL is ``https://my-ancestry-site.example.com``, the base URL is ``https://my-ancestry-site.example.com``.
        """
        url_parts = urlsplit(self.url)
        return f"{url_parts.scheme}://{url_parts.netloc}"

    @property
    def default_locale(self) -> ProjectLocale:
        """
        The default locale.
        """
        return next(iter(self.locales))

    @property
    def multilingual(self) -> bool:
        """
        Whether the project is multilingual.
        """
        return len(self.locales) > 1

    @property
    def root_path(self) -> str:
        """
        The project's public URL's root path.

        If the public URL is ``https://example.com``, the root path is an empty string.
        If the public URL is ``https://example.com/my-ancestry-site``, the root path is ``/my-ancestry-site``.
        """
        return urlsplit(self.url).path.rstrip("/")


@final
@ObjectDefinition(
    label=_("Project configuration"),
    samples=(
        Sample(
            lambda: ProjectConfig(title="Betty", url="https://example.com"),
            label="Minimal",
            size=Size.MINIMAL,
        ),
        Sample(
            lambda: ProjectConfig(
                author="Bart Feenstra",
                clean_urls=True,
                copyright_notice=CopyrightNoticeManufacturer.definition.samples.get(
                    Size.FULL
                ).subject,
                copyright_notices=[
                    CopyrightNoticeDefinitionConfig.definition.samples.get(
                        Size.FULL
                    ).subject
                ],
                debug=True,
                generate_entity_list_html=["person", "place"],
                event_types=[
                    EventTypeDefinitionConfig.definition.samples.get(Size.FULL).subject
                ],
                genders=[
                    GenderDefinitionConfig.definition.samples.get(Size.FULL).subject
                ],
                logo=builtin_asset_directory
                / "public"
                / "static"
                / "betty-512x512.png",
                license=LicenseManufacturer.definition.samples.get(Size.FULL).subject,
                licenses=[
                    LicenseDefinitionConfig.definition.samples.get(Size.FULL).subject
                ],
                lifetime_threshold=123,
                locales=[ProjectLocale.definition.samples.get(Size.FULL).subject],
                name="betty-ancestry",
                place_types=[
                    PlaceTypeDefinitionConfig.definition.samples.get(Size.FULL).subject
                ],
                roles=[RoleDefinitionConfig.definition.samples.get(Size.FULL).subject],
                title="Betty's ancestry",
                url="https://ancestry.example.com/betty",
            ),
            label="Full",
            size=Size.FULL,
        ),
    ),
)
class ProjectConfig(_ProjectConfig, Object, AttrFreezable):
    """
    Configuration for a :py:class:`betty.project.Project`.

    .. data:: betty.project:ProjectConfig
    """

    copyright_notice = OwnerAttr(CopyrightNoticeManufacturer).setter(
        CopyrightNoticeManufacturer.resolve
    )
    """
    The project-wide copyright notice.
    """

    @copyright_notice.default
    def copyright_notice(self) -> CopyrightNoticeManufacturer:  # noqa: D102
        from betty.copyright_notices.project_author import ProjectAuthor

        return CopyrightNoticeManufacturer(ProjectAuthor)

    copyright_notices = new_plugin_definition_datas_attr(
        CopyrightNoticeDefinition, CopyrightNoticeDefinitionConfig
    )
    """
    The :py:class:`betty.copyright_notice.CopyrightNotice` plugins created by this project.
    """

    enrichers = CollectionOwnerAttr(
        FieldDefinition(
            CatalogDefinition(
                value=EnricherManufacturer,
                label=EnricherDefinition.definition.label_plural,
                manufacturer=lambda values: DictCatalog(
                    lambda data: data.plugin_id,
                    values or (),
                    key=resolve_id,
                    value=EnricherManufacturer.resolve,
                ),
            ),
            optional=True,
            porter=OmitFieldPorter.new(not_),
        )
    )
    """
    The enrichers to enable for the project.
    """

    event_types = new_plugin_definition_datas_attr(
        EventTypeDefinition, EventTypeDefinitionConfig
    )
    """
    The :py:class:`betty.event_type.EventType` plugins created by this project.
    """

    service_providers = CollectionOwnerAttr(
        FieldDefinition(
            CatalogDefinition(
                value=ServiceProviderManufacturer,
                label=ServiceProviderDefinition.definition.label_plural,
                manufacturer=lambda values: DictCatalog(
                    lambda data: data.plugin_id,
                    values or (),
                    key=resolve_id,
                    value=ServiceProviderManufacturer.resolve,
                ),
            ),
            optional=True,
            porter=OmitFieldPorter.new(not_),
        )
    )
    """
    The service providers to enable for the project.
    """

    genders = new_plugin_definition_datas_attr(GenderDefinition, GenderDefinitionConfig)
    """
    The :py:class:`betty.gender.Gender` plugins created by this project.
    """

    license = OwnerAttr(LicenseManufacturer).setter(LicenseManufacturer.resolve)
    """
    The project-wide license.
    """

    @license.default  # noqa: A003
    def license(self) -> LicenseManufacturer:  # noqa: D102
        return LicenseManufacturer(AllRightsReserved)

    licenses = new_plugin_definition_datas_attr(
        LicenseDefinition, LicenseDefinitionConfig
    )
    """
    The :py:class:`betty.license.License` plugins created by this project.
    """

    loaders = CollectionOwnerAttr(
        FieldDefinition(
            CatalogDefinition(
                value=LoaderManufacturer,
                label=LoaderDefinition.definition.label_plural,
                manufacturer=lambda values: DictCatalog(
                    lambda data: data.plugin_id,
                    values or (),
                    key=resolve_id,
                    value=LoaderManufacturer.resolve,
                ),
            ),
            optional=True,
            porter=OmitFieldPorter.new(not_),
        )
    )
    """
    The loaders to enable for the project.
    """

    place_types = new_plugin_definition_datas_attr(
        PlaceTypeDefinition, PlaceTypeDefinitionConfig
    )
    """
    The :py:class:`betty.place_type.PlaceType` plugins created by this project.
    """

    roles = new_plugin_definition_datas_attr(RoleDefinition, RoleDefinitionConfig)
    """
    The :py:class:`betty.role.Role` plugins created by this project.
    """

    def __init__(
        self,
        *,
        title: AnyLocalizable,
        url: str,
        author: AnyLocalizable | None = None,
        clean_urls: bool = False,
        copyright_notice: ResolvableCopyrightNoticeManufacturer | None = None,
        copyright_notices: Iterable[CopyrightNoticeDefinitionConfig] = (),
        debug: bool = False,
        enrichers: Iterable[ResolvableEnricherManufacturer] = (),
        event_types: Iterable[EventTypeDefinitionConfig] = (),
        service_providers: Iterable[ResolvableServiceProviderManufacturer] = (),
        generate_entity_list_html: Iterable[ResolvableId[EntityDefinition]] = (),
        genders: Iterable[GenderDefinitionConfig] = (),
        license: ResolvableLicenseManufacturer | None = None,  # noqa: A002
        licenses: Iterable[LicenseDefinitionConfig] = (),
        lifetime_threshold: int = _ProjectConfig.default_lifetime_threshold,
        loaders: Iterable[ResolvableLoaderManufacturer] = (),
        locales: Iterable[ResolvableLocale | ProjectLocale] = (),
        logo: StrPath | None = None,
        name: ResolvableMachineName | None = None,
        per_page: int = _ProjectConfig.default_per_page,
        place_types: Iterable[PlaceTypeDefinitionConfig] = (),
        roles: Iterable[RoleDefinitionConfig] = (),
    ):
        super().__init__()
        self.author = author
        self.clean_urls = clean_urls
        if copyright_notice is not None:
            self.copyright_notice = copyright_notice
        if copyright_notices is not None:
            self.copyright_notices = copyright_notices
        self.debug = debug
        self.enrichers = enrichers
        self.event_types = event_types
        self.service_providers = service_providers
        self.generate_entity_list_html = generate_entity_list_html
        self.genders = genders
        if license is not None:
            self.license = license
        self.licenses = licenses
        self.lifetime_threshold = lifetime_threshold
        self.loaders = loaders
        if logo is not None:
            self.logo = logo
        self.locales = locales
        self.name = name
        self.per_page = per_page
        self.place_types = place_types
        self.roles = roles
        self.title = title
        self.url = url


@final
@ObjectDefinition(
    label=_("Project"),
    fields={
        Attr("ancestry"): FieldDefinition(DataDefinition(label=_("Ancestry"))),
        Attr("copyright_notice"): FieldDefinition(
            DataDefinition(label=_("Copyright notice"))
        ),
        Attr("default_locale"): FieldDefinition(
            ProjectLocale, label=_("Default locale")
        ),
        Attr("license"): FieldDefinition(DataDefinition(label=_("License"))),
        Attr("multilingual"): FieldDefinition(BoolDefinition(label=_("Multilingual"))),
    },
)
class Project(_ProjectConfig, HasAssets, HasPluginDiscovery, Data[ObjectDefinition]):
    """
    Define a Betty project.

    A project combines project configuration and the resulting ancestry.

    .. list-table::
       :widths: 10 20
       :header-rows: 0

       * - Configuration
         - :py:class:`betty.project.ProjectConfig`
    """

    require: Final[_ServiceLevelRequirementGetter] = _ServiceLevelRequirementGetter()

    copyright_notice = PluginInstanceService(CopyrightNoticeDefinition)
    css_resources = PluginDefinitionsService(CssResourceDefinition)
    document_providers = PluginInstancesService(DocumentProviderDefinition)
    enrichers = PluginInstancesService(EnricherDefinition)
    jinja_filters = PluginInstancesService(JinjaFilterDefinition)
    jinja_tests = PluginInstancesService(JinjaTestDefinition)
    js_resources = PluginDefinitionsService(JsResourceDefinition)
    license = PluginInstanceService(LicenseDefinition)
    links = PluginDefinitionsService(LinkDefinition)
    loaders = PluginInstancesService(LoaderDefinition)
    renderers = PluginInstancesService(RendererDefinition)
    servers = PluginInstancesService(ServerDefinition)
    service_providers = PluginInstancesService(ServiceProviderDefinition)

    def __init__(
        self,
        *,
        app: App,
        directory: StrPath,
        title: AnyLocalizable,
        url: str,
        copyright_notice: ManufacturableCopyrightNotice | None = None,
        license: ManufacturableLicense | None = None,  # noqa: A002
        plugins: PluginDiscoveries = empty_frozen_dict,
        support: SupportPlugins = (),
    ):
        from betty.copyright_notices.project_author import ProjectAuthor

        directory = resolve_path(directory)
        asset_directory = directory / "asset"
        plugins = dict(plugins)
        plugins[AssetDirectoryDefinition] = (
            plugins.get(AssetDirectoryDefinition, ()),
            AssetDirectoryDefinition(
                "project",
                assets=asset_directory,
                after=lambda other: other != builtin.id,
                before={builtin},
                auto=True,
            ),
        )
        super().__init__(
            plugin_discoveries=plugins, support_plugins=support, upstream=app
        )
        cls = type(self)
        cls.copyright_notice.add_init_plugins(self, copyright_notice or ProjectAuthor)
        cls.license.add_init_plugins(self, license or AllRightsReserved)
        self.ancestry: Final[EntityPool] = EntityPool()
        """
        The project's ancestry.
        """
        self.app: Final[App] = app
        """
        The application this project runs within.
        """
        self.name = MachineName(hashid(str(directory)))
        self.title = title
        self.url = url
        self.directory: Final[Path] = directory
        """
        The project directory path.

        Betty will look for resources in this directory, and place generated artifacts there. It is expected
        that no other applications or projects share this same directory.
        """
        self.output_directory: Final[Path] = self.directory / "output"
        """
        The output directory path.
        """
        self.asset_directory: Final[Path] = asset_directory
        """
        The :doc:`asset directory path </usage/assets>`.
        """
        self.www_directory: Final[Path] = self.output_directory / "www"
        """
        The WWW directory path.
        """
        self._cache_directory = self.directory / ".cache" / version_major

    @classmethod
    async def new(cls, app: App, data: ProjectConfig, *, directory: StrPath) -> Self:
        """
        Create a new instance.
        """
        plugins = defaultdict(list)
        for plugin in (
            *data.copyright_notices,
            *data.genders,
            *data.licenses,
            *data.place_types,
            *data.roles,
        ):
            plugins[plugin.definition.plugin_type].append(plugin.new_definition())
        project = cls(
            plugins=plugins,
            app=app,
            copyright_notice=data.copyright_notice,
            directory=directory,
            license=data.license,
            title=data.title,
            url=data.url,
        )
        project.author = data.author
        project.clean_urls = data.clean_urls
        project.debug = data.debug
        cls.enrichers.add_init_plugins(project, *data.enrichers)
        project.generate_entity_list_html = data.generate_entity_list_html
        project.lifetime_threshold = data.lifetime_threshold
        cls.loaders.add_init_plugins(project, *data.loaders)
        project.locales = data.locales
        project.logo = data.logo
        project.name = data.name
        cls.service_providers.add_init_plugins(project, *data.service_providers)
        return project

    @classmethod
    @asynccontextmanager
    async def new_isolated(
        cls,
        *,
        app: App | None = None,
        directory: StrPath | None = None,
        plugins: PluginDiscoveries = empty_frozen_dict,
        support: SupportPlugins = (),
    ) -> AsyncGenerator[Self]:
        """
        Creat a new, isolated, temporary project.

        The project will not leave any traces on the system, except when it uses
        global Betty functionality such as caches.
        """
        async with AsyncExitStack() as exit_stack:
            if app is None:
                app = await exit_stack.enter_async_context(App.new_isolated())
                await exit_stack.enter_async_context(app)
            if directory is None:
                directory: StrPath = await to_thread(mkdtemp)  # ty:ignore[invalid-assignment]
                exit_stack.push_async_callback(
                    to_thread, rmtree, directory, ignore_errors=True
                )
            project = cls(
                app=app,
                directory=directory,
                plugins=plugins,
                support=support,
                title="Betty",
                url="https://example.com",
            )
            cls.cache.override(project, Service(NoOpStore()))
            cls.localizers.override(project, Service(LocalizerRepository()))
            yield project

    def localize_www_directory(self, locale: Locale) -> Path:
        """
        Get the WWW directory path for a locale.
        """
        if self.multilingual:
            return self.www_directory / self.locales[locale].slug
        return self.www_directory

    @service
    def localizers(self) -> LocalizerRepository:
        """
        The available localizers.
        """
        return LocalizerRepository(
            translations=TranslationsRepository(
                assets=self.assets, cache=self.binary_file_cache
            )
        )

    @service
    async def public_localizers(self) -> Sequence[Localizer]:
        """
        The public localizers.
        """
        return await gather(*[
            self.localizers.get(locale.locale) for locale in self.locales
        ])

    @service
    async def url_generator(self) -> UrlGenerator:
        """
        The URL generator.
        """
        from betty.url_generators.dispatcher import UrlGeneratorDispatcher
        from betty.url_generators.entity import EntityUrlGenerator
        from betty.url_generators.entity_type import EntityTypeUrlGenerator
        from betty.url_generators.entity_url import EntityUrlUrlGenerator
        from betty.url_generators.localized_path_url import LocalizedPathUrlUrlGenerator
        from betty.url_generators.passthrough import PassthroughUrlGenerator
        from betty.url_generators.path import PathUrlGenerator
        from betty.url_generators.static_path_url import StaticPathUrlUrlGenerator

        path_url_generator = await PathUrlGenerator.new(self)
        entity_url_generator = EntityUrlGenerator(path_url_generator)
        return UrlGeneratorDispatcher(
            EntityTypeUrlGenerator(path_url_generator),
            entity_url_generator,
            EntityUrlUrlGenerator(self.ancestry, entity_url_generator),
            LocalizedPathUrlUrlGenerator(path_url_generator),
            StaticPathUrlUrlGenerator(path_url_generator),
            PassthroughUrlGenerator(),
        )

    @service
    async def jinja(self) -> Environment:
        """
        The Jinja2 environment.
        """
        from betty.jinja import new_environment

        return await new_environment(self)

    @service
    async def renderer(self) -> RenderDispatcher:
        """
        The content renderer.
        """
        return RenderDispatcher(*await gather(*self.renderers))

    @service
    def privatizer(self) -> Privatizer:
        """
        The privatizer.
        """
        return Privatizer(self.lifetime_threshold, ui=self.app.ui)

    async def new_document(
        self,
        resource: object = None,
        resource_url: object = None,
        /,
        *,
        media_type: ResolvableMediaType | None = None,
        **document_vars: Any,
    ) -> Document:
        """
        Create a new document.
        """
        return Document(
            resource,
            resource_url,
            media_type=media_type,
            **{
                key: value
                for document_provider in await gather(*self.document_providers)
                for (key, value) in document_provider.new_document_vars().items()
            },
            **document_vars,
        )

    @service
    def cache(self) -> TransientStore[Any]:
        """
        The project cache.
        """
        return TransientPickledFileStore[Any](self._cache_directory)

    @service
    def binary_file_cache(self) -> TransientBinaryFileStore:
        """
        The project binary file cache.
        """
        return TransientBinaryFileStore(self._cache_directory)
