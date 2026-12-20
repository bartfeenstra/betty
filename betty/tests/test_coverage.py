__lazy_modules__ = {"betty.test.coverage", "collections.abc", "contextlib"}

import re
from abc import ABCMeta, abstractmethod
from collections.abc import Iterable
from contextlib import suppress
from types import FunctionType, ModuleType
from typing import final, override

import pytest

from betty.test.coverage import (
    Coverage,
    CoverageExpectation,
    CoverageFailure,
    Item,
    Items,
    Match,
    Sources,
    Tests,
    map_covers,
    match_abstract_method,
    match_dataclass_method,
    match_method,
    match_module,
    match_not,
    match_public,
)
from betty.tests.conftest import Duration

_is_dev_upper_camel_case_pattern = re.compile("^Dev[^a-z]|$")


def _is_dev(item: Item, /) -> bool:
    if item.name.startswith("dev_"):
        return True
    return bool(_is_dev_upper_camel_case_pattern.fullmatch(item.name))


def _match_dev(item: Item, /) -> Match:
    return Match(_is_dev(item), "for Betty development purposes only")


_is_test_upper_camel_case_pattern = re.compile("^Test[^a-z]|$")


def _is_test(item: Item, /) -> bool:
    if item.name.startswith("test_"):
        return True
    return bool(_is_test_upper_camel_case_pattern.fullmatch(item.name))


def _match_test(item: Item, /) -> Match:
    return Match(_is_test(item), "a test")


class _SourceMapper(metaclass=ABCMeta):
    _item_type: type

    @final
    def __call__(self, cov: Coverage, source: Item, tests: Items, /) -> Iterable[Item]:
        if isinstance(source.subject, self._item_type):
            test_module_parts = [cov.tests.root]
            source_module = (
                source.subject.__name__
                if isinstance(source.subject, ModuleType)
                else source.subject.__module__
            )
            source_module_parts = source_module[len(cov.sources.root) + 1 :].split(".")
            source_module_name = None
            if source_module_parts:
                source_module_name = source_module_parts.pop()
            if source_module_parts:
                test_module_parts.extend(source_module_parts)
            if source_module_name:
                test_module_parts.append(f"test_{source_module_name}")
            yield from self._map(source, tests, ".".join(test_module_parts))

    @abstractmethod
    def _map(self, source: Item, tests: Items, test_module: str, /) -> Iterable[Item]:
        pass


@final
class _ModuleMapper(_SourceMapper):
    _item_type = ModuleType

    @override
    def _map(self, source: Item, tests: Items, test_module: str, /) -> Iterable[Item]:
        with suppress(KeyError):
            yield tests[test_module]


@final
class _ClassMapper(_SourceMapper):
    _item_type = type

    @override
    def _map(self, source: Item, tests: Items, test_module: str, /) -> Iterable[Item]:
        with suppress(KeyError):
            yield tests[f"{test_module}:Test{source.name}"]


@final
class _FunctionMapper(_SourceMapper):
    _item_type = FunctionType

    @override
    def _map(self, source: Item, tests: Items, test_module: str, /) -> Iterable[Item]:
        exact = f"test_{source.name}"
        if source.parent:
            if isinstance(source.parent.subject, type):
                exact = f"Test{source.parent.name}.{exact}"
            exact = f"{test_module}:{exact}"
        with suppress(KeyError):
            yield tests[exact]
        prefix = f"{exact}__"
        for test in tests:
            if test.startswith(prefix):
                yield tests[test]


class TestCoverage:
    @pytest.mark.duration(Duration.SECONDS)
    async def test(self, subtests: pytest.Subtests) -> None:
        try:
            await Coverage(
                Sources(
                    "betty",
                    [
                        match_public,
                        match_not(match_module("betty.test", "betty.tests")),
                        match_not(_match_dev),
                        match_not(match_abstract_method),
                        match_not(match_dataclass_method),
                        # Legacy matches for parity with the original coverage testing API.
                        match_not(match_method("__init__")),
                        match_not(match_method("__new__")),
                    ],
                    [CoverageExpectation(*_missing_source_coverage)],
                    [
                        map_covers,
                        _ModuleMapper(),
                        _ClassMapper(),
                        _FunctionMapper(),
                    ],
                ),
                Tests("betty.tests", [_match_test]),
            ).test()
        except* CoverageFailure as failures:
            for failure in failures.exceptions:
                with subtests.test():  # pragma: no cover
                    raise failure from None


_missing_source_coverage: Iterable[str] = (
    "betty.assertions.plugin:assert_plugin",
    "betty.babel:run_babel",
    "betty.enrichers.privatizer:Privatizer.enrich",
    "betty.frozen:frozen",
    "betty.functools:Result.result",
    "betty.gettext:new_translation",
    "betty.gettext:update_builtin_translations",
    "betty.gettext:update_translations",
    "betty.job.scheduler:Scheduler.__aenter__"
    "betty.job.scheduler:Scheduler.__anext__"
    "betty.jinja:context_document",
    "betty.localizables.gettext:_",
    "betty.localizables.gettext:gettext",
    "betty.localizables.gettext:ngettext",
    "betty.localizables.gettext:npgettext",
    "betty.localizables.gettext:pgettext",
    "betty.npm:npm",
    "betty.privacy.privatizer:Privatizer.has_expired",
    "betty.service_providers.maps:Maps.webpack_entry_point_cache_keys",
    "betty.service_providers.raspberry_mint:RaspberryMint.webpack_entry_point_cache_keys",
    "betty.service_providers.trees:Trees.webpack_entry_point_cache_keys",
    "betty.service_providers.webpack.build:webpack_build_id",
    "betty.user.logging:UiHandler.bootstrap",
    "betty.user.logging:UiHandler.shutdown",
    "betty.wiki.client:Summary.__hash__",
)
assert sorted(_missing_source_coverage) == list(_missing_source_coverage)
