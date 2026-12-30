__lazy_modules__ = {"betty.classtools.base", "pytest"}

import pytest

from betty.classtools.base import ExtraBase, InvalidMeta, MissingBase, assert_base


class TestInvalidMeta:
    def test(self) -> None:
        class _Meta(type):
            pass

        assert str(InvalidMeta(object, _Meta))


class TestMissingBase:
    def test(self) -> None:
        class _Base:
            pass

        assert str(MissingBase(object, _Base))


class TestExtraBase:
    def test(self) -> None:
        class _Base:
            pass

        assert str(ExtraBase(object, _Base))


def test_assert_base__valid_minimal() -> None:
    assert_base(object)


def test_assert_base__valid_base() -> None:
    class _Base:
        pass

    class _Sub(_Base):
        pass

    assert_base(_Sub, _Base)


def test_assert_base__valid_meta() -> None:
    class _Meta(type):
        pass

    class _SubMeta(_Meta):
        pass

    class _Sub(metaclass=_SubMeta):
        pass

    assert_base(_Sub, meta=_Meta)


def test_assert_base__invalid_meta() -> None:
    class _Meta(type):
        pass

    with pytest.raises(InvalidMeta):
        assert_base(object, meta=_Meta)


def test_assert_base__missing() -> None:
    class _Base:
        pass

    with pytest.raises(MissingBase):
        assert_base(object, _Base)


def test_assert_base__extra() -> None:
    class _Base:
        pass

    class _Sub(_Base):
        pass

    with pytest.raises(ExtraBase):
        assert_base(_Sub)
