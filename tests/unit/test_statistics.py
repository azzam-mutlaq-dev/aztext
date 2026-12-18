import copy
import dataclasses
import json
import pickle
from collections.abc import Mapping

import pytest

from aztext import AzTextTypeError, analyze_text, word_frequencies
from aztext.analysis.statistics import count_sentences, split_paragraphs

TEXT = "One two. Two three!"


def test_basic_metrics_exact():
    s = analyze_text(TEXT)
    assert s.char_count == 19
    assert s.non_whitespace_char_count == 16
    assert s.word_count == 4
    assert s.sentence_count == 2
    assert s.paragraph_count == 1
    assert s.average_token_length == 3.5
    assert s.unique_word_count == 3
    assert s.vocabulary_diversity == 0.75
    assert s.frequency_distribution == {"two": 2, "one": 1, "three": 1}
    assert list(s.frequency_distribution) == ["two", "one", "three"]


def test_case_sensitive_counts():
    s = analyze_text(TEXT, lowercase=False)
    assert s.unique_word_count == 4
    assert s.vocabulary_diversity == 1.0
    assert list(s.frequency_distribution) == ["One", "two", "Two", "three"]
    assert s.average_token_length == 3.5  # unaffected by the lowercase option


def test_empty_and_whitespace_only():
    for text in ("", " ", "\n\t \n"):
        s = analyze_text(text)
        assert s.word_count == 0
        assert s.sentence_count == 0
        assert s.paragraph_count == 0
        assert s.average_token_length == 0.0
        assert s.unique_word_count == 0
        assert s.vocabulary_diversity == 0.0
        assert s.frequency_distribution == {}
        assert s.char_count == len(text)
        assert s.non_whitespace_char_count == 0


def test_code_points_not_graphemes():
    assert analyze_text("é").char_count == 2
    assert analyze_text("👨‍👩‍👧").char_count == 5
    assert analyze_text("a b c").non_whitespace_char_count == 3


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("single line", 1),
        ("line1\nline2", 1),
        ("a\n\nb", 2),
        ("a\n\n\nb\n  \nc", 3),
        ("a\r\n\r\nb", 2),
        ("a b", 2),
        ("\n\n", 0),
        ("", 0),
        ("  a\n\n", 1),
    ],
)
def test_paragraph_count(text, expected):
    assert analyze_text(text).paragraph_count == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Hello! How are you? I'm fine.", 3),
        ("Pi is 3.14 okay", 1),
        ("Wait... what?!", 2),
        ("No terminator", 1),
        ("مرحبا. كيف الحال؟ بخير", 3),
        ("...", 0),
        ('"Hi." He said.', 2),
        ("Title\n\nBody text here", 2),
        ("a.b.c", 1),
        ("Dr. Smith left.", 2),  # documented over-count on abbreviations
        ("یہ ہے۔ وہ ہے۔", 2),
        ("", 0),
    ],
)
def test_sentence_count_heuristic(text, expected):
    assert count_sentences(text) == expected
    assert analyze_text(text).sentence_count == expected


def test_split_paragraphs():
    assert split_paragraphs("a\nb\n\n\nc") == ["a\nb", "c"]
    assert split_paragraphs("") == []


def test_arabic_and_mixed_statistics(arabic_sample):
    s = analyze_text(arabic_sample)
    assert s.word_count == 2
    assert s.char_count == len(arabic_sample)
    m = analyze_text("Hello مرحبا World 123")
    assert m.word_count == 4
    assert m.unique_word_count == 4


def test_numbers_count_as_words():
    s = analyze_text("3.14 and 42")
    assert s.word_count == 3


def test_to_dict_is_json_serializable():
    d = analyze_text(TEXT).to_dict()
    assert d["word_count"] == 4
    assert json.loads(json.dumps(d)) == d
    assert isinstance(d["frequency_distribution"], dict)


def test_frozen():
    s = analyze_text(TEXT)
    with pytest.raises(dataclasses.FrozenInstanceError):
        s.word_count = 1  # type: ignore[misc]


def test_frequency_distribution_is_a_read_only_independent_copy():
    from aztext.analysis.statistics import TextStatistics

    source = {"one": 1}
    stats = TextStatistics(3, 3, 1, 1, 1, 3.0, 1, 1.0, source)
    source["two"] = 2
    assert isinstance(stats.frequency_distribution, Mapping)
    assert dict(stats.frequency_distribution) == {"one": 1}
    with pytest.raises(TypeError):
        stats.frequency_distribution["one"] = 10  # type: ignore[index]
    with pytest.raises(TypeError):
        stats.frequency_distribution.update({"two": 2})
    with pytest.raises(TypeError, match="already initialized"):
        stats.frequency_distribution.__init__({"changed": 9})
    for mutate in (
        lambda: dict.__setitem__(stats.frequency_distribution, "two", 2),
        lambda: dict.update(stats.frequency_distribution, {"two": 2}),
        lambda: dict.__delitem__(stats.frequency_distribution, "one"),
        lambda: dict.clear(stats.frequency_distribution),
        lambda: dict.pop(stats.frequency_distribution, "one"),
        lambda: dict.popitem(stats.frequency_distribution),
        lambda: dict.setdefault(stats.frequency_distribution, "two", 2),
        lambda: dict.__ior__(stats.frequency_distribution, {"two": 2}),
        lambda: dict.__init__(stats.frequency_distribution, {"changed": 9}),
    ):
        with pytest.raises(TypeError):
            mutate()
    with pytest.raises(TypeError, match="read-only"):
        stats.frequency_distribution._initialized = False
    with pytest.raises(TypeError, match="read-only"):
        del stats.frequency_distribution._initialized

    exported = stats.to_dict()
    assert isinstance(exported["frequency_distribution"], dict)
    exported["frequency_distribution"]["one"] = 99  # type: ignore[index]
    assert dict(stats.frequency_distribution) == {"one": 1}
    assert json.loads(json.dumps(dict(stats.frequency_distribution))) == {"one": 1}
    assert dataclasses.asdict(stats)["frequency_distribution"] == {"one": 1}
    assert copy.copy(stats.frequency_distribution) is stats.frequency_distribution
    assert copy.deepcopy(stats.frequency_distribution) == {"one": 1}
    restored = pickle.loads(pickle.dumps(stats.frequency_distribution))  # noqa: S301 # nosec B301 — roundtrip uses only local trusted bytes
    assert restored == stats.frequency_distribution
    with pytest.raises(TypeError):
        restored["one"] = 99  # type: ignore[index]
    assert stats.frequency_distribution.__reduce__() == (
        type(stats.frequency_distribution),
        ({"one": 1},),
    )


def test_word_frequencies_accepts_list_and_generator():
    assert word_frequencies(["b", "a", "b"]) == {"b": 2, "a": 1}
    assert word_frequencies((token for token in ["A", "a"]), lowercase=True) == {"a": 2}


def test_word_frequencies_order_and_lowercase():
    assert word_frequencies(["b", "a", "b", "c", "a"]) == {"b": 2, "a": 2, "c": 1}
    assert list(word_frequencies(["b", "a", "b", "c", "a"])) == ["b", "a", "c"]
    assert word_frequencies(["A", "a"], lowercase=True) == {"a": 2}
    assert word_frequencies(["A", "a"]) == {"A": 1, "a": 1}
    assert word_frequencies([]) == {}


def test_validation():
    with pytest.raises(AzTextTypeError):
        analyze_text(None)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        analyze_text("a", lowercase="yes")  # type: ignore[arg-type]


@pytest.mark.parametrize("tokens", [None, "single", ["ok", 1], [None]])
def test_word_frequencies_rejects_invalid_tokens(tokens):
    with pytest.raises(AzTextTypeError):
        word_frequencies(tokens)


@pytest.mark.parametrize("lowercase", [None, "yes", 0, 1])
def test_word_frequencies_requires_bool_lowercase(lowercase):
    with pytest.raises(AzTextTypeError):
        word_frequencies(["word"], lowercase=lowercase)
