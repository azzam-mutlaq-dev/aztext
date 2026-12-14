import pytest

from aztext.utils.unicode import (
    is_punctuation,
    is_symbol,
    normalize_line_breaks,
    replace_where,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("a\r\nb", "a\nb"),
        ("a\rb", "a\nb"),
        ("a\x85b", "a\nb"),
        ("a b", "a\nb"),
        ("a b", "a\n\nb"),
        ("a\nb", "a\nb"),
        ("a\r\n\r\nb", "a\n\nb"),
        ("a\x0bb\x0cc", "a\x0bb\x0cc"),
        ("", ""),
    ],
)
def test_normalize_line_breaks(raw, expected):
    assert normalize_line_breaks(raw) == expected


@pytest.mark.parametrize(
    ("char", "punct", "symbol"),
    [
        (",", True, False),
        ("،", True, False),
        ("؟", True, False),
        ("$", False, True),
        ("+", False, True),
        ("😀", False, True),
        ("a", False, False),
        ("5", False, False),
        (" ", False, False),
    ],
)
def test_punctuation_and_symbol_predicates(char, punct, symbol):
    assert is_punctuation(char) is punct
    assert is_symbol(char) is symbol


def test_replace_where():
    assert replace_where("a,b;c", is_punctuation) == "abc"
    assert replace_where("a,b;c", is_punctuation, " ") == "a b c"
