"""
The code coverage testing API.
"""

from __future__ import annotations

__lazy_modules__ = {
    "asyncio",
    "betty.fqn",
    "collections",
    "inspect",
    "pathlib",
    "pkgutil",
    "types",
}

from asyncio import gather, to_thread
from collections import defaultdict
from dataclasses import dataclass, is_dataclass, replace
from inspect import isclass, isfunction
from pathlib import Path
from pkgutil import iter_modules, resolve_name
from types import FunctionType, ModuleType
from typing import TYPE_CHECKING, Any, Final, final

from betty.fqn import fqn, relative_to

if TYPE_CHECKING:
    from collections.abc import (
        AsyncIterable,
        Callable,
        Collection,
        Iterable,
        Mapping,
        Sequence,
    )


type Matcher = Callable[[Item], Match]
"""
Check if an item matches a condition.
"""

type Items = Mapping[str, Item]
"""
Items, keyed by their fully-qualified name.
"""


type SourceMapper = Callable[[Coverage, Item, Items], Iterable[Item]]
"""
Map a source item to test items.
"""

type Mappings = Mapping[str, Collection[Item]]
"""
The names of items from one index mapped to items from another.
"""

type Expectation = Callable[[Item, Mappings], Iterable[CoverageFailure]]
"""
An expectation.
"""


@final
class Item:
    """
    An item.
    """

    __slots__ = ("fqn", "ignores", "is_unit", "matches", "name", "parent", "subject")

    def __init__(
        self,
        name: str,
        subject: Any,
        parent: Item | None,
        /,
        *,
        matches: Sequence[Match] = (),
    ):
        # @todo If we go ahead using .__dict__ instead of getmembers(), we cannot fqn() directly from the value
        # @todo
        separator = ":" if isinstance(parent.subject, ModuleType) else "."
        self.fqn: Final[str] = parent.fqn + separator + name
        ignores = tuple(match.message for match in matches if not match.is_match)
        if parent:
            ignores += parent.ignores
        self.ignores: Final[tuple[str, ...]] = ignores
        self.is_unit: Final[bool] = not isinstance(subject, ModuleType | type)
        self.name: Final[str] = name
        self.matches: Final[Collection[Match]] = matches
        self.parent: Final[Item | None] = parent
        self.subject: Final[Any] = subject


@final
@dataclass(frozen=True, slots=True)
class Match:
    """
    A match.
    """

    _is_match: bool
    _message: str
    negate: bool = False

    @property
    def is_match(self) -> bool:
        """
        Whether this is a match or not.
        """
        return not self._is_match if self.negate else self._is_match

    @property
    def message(self) -> str:
        """
        The match message.
        """
        subject = "Item"
        is_ = "is" if self.is_match else "is not"
        return f"{subject} {is_} {self._message}"


def match_not(matcher: Matcher, /) -> Matcher:
    """
    Negate a match.
    """

    def _match_not(item: Item, /) -> Match:
        match = matcher(item)
        return replace(match, negate=not match.negate)

    return _match_not


def match_public(item: Item, /) -> Match:
    """
    Match public items.
    """
    return Match(not item.name.startswith("_") or item.name.endswith("_"), "public")


def match_module(*modules: str) -> Matcher:
    """
    Match items that are one of the given modules.
    """
    modules = modules
    message = f"one of {', '.join(modules)}."

    def _match_module(item: Item, /) -> Match:
        return Match(any(relative_to(module, item.fqn) for module in modules), message)

    return _match_module


def match_method(method: str, /) -> Matcher:
    """
    Match items that are methods with the given name.
    """

    def _match_method(item: Item, /) -> Match:
        return Match(
            item.parent is not None
            and isinstance(item.parent.subject, type)
            and isinstance(item.subject, FunctionType)
            and item.name == method,
            f"{method}()",
        )

    return _match_method


def match_abstract_method(item: Item, /) -> Match:
    """
    Match abstract methods.
    """
    return Match(hasattr(item.subject, "__isabstractmethod__"), "an abstract method")


def _is_dataclass_method(item: Item, /) -> bool:
    if item.parent and is_dataclass(item.parent.subject):
        params = item.parent.subject.__dataclass_params__
        if params.eq and item.name == "__eq__":
            return True
        if params.init and item.name == "__init__":
            return True
        if params.repr and item.name == "__repr__":
            return True
        if hasattr(item.subject, "__code__"):
            if "dataclasses" in item.subject.__code__.co_filename:
                return True
            if "FrozenInstanceError" in item.subject.__code__.co_freevars:
                return True
    return False


def match_dataclass_method(item: Item, /) -> Match:
    """
    Match dataclass methods.
    """
    return Match(_is_dataclass_method(item), "generated by @dataclass")


@final
class CoverageExpectation:
    """
    Expect that each item is mapped to one or more items from the other index.
    """

    def __init__(self, *missings: str):
        # @todo Somehow ensure that all these items do actually exist, and they are being used!
        self._missings = set(missings)

    def __call__(  # noqa: D102
        self,
        item: Item,
        mappings: Mappings,
        /,
    ) -> Iterable[CoverageFailure]:
        if item.fqn in self._missings:
            if mappings[item.fqn]:
                yield CoverageFailure(
                    f"{item.fqn} was declared missing, but is unexpectedly covered by {', '.join([mapped.name for mapped in mappings[item.fqn]])}"
                )
        elif not mappings[item.fqn] and not tuple(item.ignores):
            if not item.is_unit:
                return
            if (
                item.parent
                and not mappings[item.parent.fqn]
                and not tuple(item.parent.ignores)
            ):
                # If the parent has the same failure, do not keep emit anything for its children.
                return
            yield CoverageFailure(f"{item.fqn} is unexpectedly not covered by anything")


@dataclass(frozen=True, slots=True)
class Index:
    """
    An item index.
    """

    root: str
    matchers: Collection[Matcher] = ()
    expectations: Collection[Expectation] = ()

    async def build(self) -> Items:
        """
        Build the index.
        """
        return {
            fqn(item.subject): item
            async for item in self._index(Item(resolve_name(self.root), None))
        }

    async def _index(self, parent: Item, /) -> AsyncIterable[Item]:
        for child in map(
            self._match, [child async for child in self._index_children(parent)]
        ):
            if relative_to(self.root, child.fqn):
                yield child
                async for grandchild in self._index(child):
                    yield grandchild

    async def _index_children(self, parent: Item, /) -> AsyncIterable[Item]:
        if parent.is_unit:
            return
        if isinstance(parent.subject, ModuleType):
            parent_path = Path(parent.subject.__file__)
            if parent_path.name == "__init__.py":
                for submodule_info in await to_thread(
                    iter_modules, [parent_path.parent]
                ):
                    submodule_fqn = parent.fqn + "." + submodule_info.name
                    submodule = resolve_name(submodule_fqn)
                    yield Item(submodule, parent)
            async for item in self._index_child___dict__(
                parent, lambda member: isclass(member) or isfunction(member)
            ):
                yield item
        if isinstance(parent.subject, type):
            async for item in self._index_child___dict__(parent, isfunction):
                yield item

    async def _index_child___dict__(
        self, parent: Item, predicate: Callable[[Any], bool], /
    ) -> AsyncIterable[Item]:
        # @todo Instead of using inspect.getmembers() and relative_to(), simply iterate over parent.subject.__dict__, if we can?
        # @todo
        for member in parent.subject.__dict__.values():
            member_item = Item(member, parent)
            yield member_item

    def _match(self, item: Item, /) -> Item:
        return Item(
            item.subject,
            item.parent,
            matches=(*item.matches, *(matcher(item) for matcher in self.matchers)),
        )


@final
@dataclass(frozen=True, slots=True)
class Sources(Index):
    """
    A source index.
    """

    mappers: Collection[SourceMapper] = ()


@final
class Tests(Index):
    """
    A test index.
    """


_covers_sources_attr = "__covers_sources__"


def covers(*sources: Any) -> Callable:
    """
    Explicitly declare which source items are covered by a test item.
    """

    def _covers[TestT](test: TestT, /) -> TestT:
        setattr(test, _covers_sources_attr, set(map(fqn, sources)))
        return test

    return _covers


def map_covers(_cov: Coverage, source: Item, tests: Items, /) -> Iterable[Item]:
    """
    Map sources to tests decorated with :py:func:`betty.test.coverage.covers`.
    """
    for test in tests.values():
        if source.fqn in getattr(test.subject, _covers_sources_attr, set()):
            yield test


@final
@dataclass(frozen=True, slots=True)
class Coverage:
    """
    The code coverage tester.
    """

    sources: Sources
    tests: Tests

    async def test(self) -> None:
        """
        Test the coverage.
        """
        sources, tests = await gather(self.sources.build(), self.tests.build())
        source_mappings = defaultdict(list)
        test_mappings = defaultdict(list)
        for source_name, source in sources.items():
            for mapper in self.sources.mappers:
                mappings = mapper(self, source, tests)
                source_mappings[source_name].extend(mappings)
                for test in mappings:
                    test_mappings[test].append(source_name)
        failures = []
        for expectation in self.sources.expectations:
            for source in sources.values():
                failures.extend(expectation(source, source_mappings))
        for expectation in self.tests.expectations:
            for test in tests.values():
                failures.extend(expectation(test, test_mappings))
        if failures:
            raise ExceptionGroup("Coverage failure(s)", failures)


@final
class CoverageFailure(Exception):
    """
    A code coverage failure.
    """
