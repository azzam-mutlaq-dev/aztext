import pytest

from aztext.exceptions import AzTextError, AzTextTypeError, AzTextValueError
from aztext.utils import validation as v


def test_exception_hierarchy():
    assert issubclass(AzTextTypeError, (AzTextError, TypeError))
    assert issubclass(AzTextValueError, (AzTextError, ValueError))


def test_ensure_str_returns_same_object():
    s = "abc"
    assert v.ensure_str(s) is s


@pytest.mark.parametrize("bad", [None, b"x", 1, 1.5, ["a"], object(), bytearray(b"a")])
def test_ensure_str_rejects_non_str(bad):
    with pytest.raises(AzTextTypeError, match="text must be str"):
        v.ensure_str(bad)


def test_ensure_str_uses_name_in_message():
    with pytest.raises(AzTextTypeError, match="foo must be str, not int"):
        v.ensure_str(3, "foo")


def test_ensure_str_accepts_str_subclass():
    class S(str):
        pass

    assert v.ensure_str(S("x")) == "x"


@pytest.mark.parametrize("bad", [0, 1, "false", None, 1.0])
def test_ensure_bool_rejects_non_bool(bad):
    with pytest.raises(AzTextTypeError, match="flag must be bool"):
        v.ensure_bool(bad, "flag")


@pytest.mark.parametrize("ok", [True, False])
def test_ensure_bool_accepts_bool(ok):
    assert v.ensure_bool(ok, "flag") is ok


def test_ensure_choice():
    assert v.ensure_choice("a", "opt", ("a", "b")) == "a"
    with pytest.raises(AzTextValueError, match="opt must be one of 'a', 'b'"):
        v.ensure_choice("c", "opt", ("a", "b"))
    with pytest.raises(AzTextTypeError):
        v.ensure_choice(1, "opt", ("a", "b"))  # type: ignore[type-var]


def test_ensure_int():
    assert v.ensure_int(3, "n") == 3
    assert v.ensure_int(0, "n", minimum=0) == 0
    with pytest.raises(AzTextValueError, match="n must be >= 0; got -1"):
        v.ensure_int(-1, "n", minimum=0)
    for bad in (True, 1.0, "1", None):
        with pytest.raises(AzTextTypeError):
            v.ensure_int(bad, "n")


def test_ensure_optional_int():
    assert v.ensure_optional_int(None, "n") is None
    assert v.ensure_optional_int(5, "n", minimum=1) == 5
    with pytest.raises(AzTextValueError):
        v.ensure_optional_int(0, "n", minimum=1)
    with pytest.raises(AzTextTypeError):
        v.ensure_optional_int("5", "n")


def test_ensure_str_collection():
    assert v.ensure_str_collection(["a", "b", "a"], "sw") == frozenset({"a", "b"})
    assert v.ensure_str_collection((), "sw") == frozenset()
    assert v.ensure_str_collection(iter(["x"]), "sw") == frozenset({"x"})


@pytest.mark.parametrize("bad", ["the", b"the"])
def test_ensure_str_collection_rejects_bare_strings(bad):
    with pytest.raises(AzTextTypeError, match="not a bare"):
        v.ensure_str_collection(bad, "sw")


def test_ensure_str_collection_rejects_non_iterable_and_bad_items():
    with pytest.raises(AzTextTypeError, match="not int"):
        v.ensure_str_collection(5, "sw")
    with pytest.raises(AzTextTypeError, match="only str items; found int"):
        v.ensure_str_collection(["a", 1], "sw")
