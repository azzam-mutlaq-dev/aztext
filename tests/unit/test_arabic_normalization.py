import pytest

from aztext import AzTextTypeError, AzTextValueError, normalize_arabic
from aztext.normalization import arabic


def test_default_removes_diacritics_and_keeps_text(arabic_sample):
    assert normalize_arabic(arabic_sample) == "السلام عليكم"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("كِتَابٌ", "كتاب"),  # kasra, fatha, tanween damm
        ("مُحَمَّدٌ", "محمد"),  # damma, fatha, shadda, tanween
        ("مَرْحَبًا", "مرحبا"),  # sukun, tanween fath
        ("كِتَابٍ", "كتاب"),  # tanween kasr
        ("الرَّحْمٰن", "الرحمن"),  # superscript alef U+0670
        ("", ""),
    ],
)
def test_remove_diacritics_exact(raw, expected):
    assert normalize_arabic(raw) == expected


def test_diacritic_scope_is_exact():
    removed = "".join(sorted(arabic.DIACRITICS))
    assert removed == "ًٌٍَُِّْٰ"
    # hamza/madda combining marks are NOT diacritics for this option
    for mark in ("ٓ", "ٔ", "ٕ"):
        assert normalize_arabic("ا" + mark) == "ا" + mark


def test_keep_diacritics():
    text = "مَرْحَبًا"
    assert normalize_arabic(text, remove_diacritics=False) == text


def test_tatweel():
    assert normalize_arabic("مــــرحبا") == "مرحبا"
    assert normalize_arabic("مــرحبا", remove_tatweel=False) == "مــرحبا"


def test_alef_normalization_exact():
    raw = "أحمد إبراهيم آمن ٱلله"
    assert normalize_arabic(raw) == raw  # off by default
    assert normalize_arabic(raw, normalize_alef=True) == "احمد ابراهيم امن الله"


def test_alef_decomposed_sequences():
    # ALEF + MADDAH ABOVE / HAMZA ABOVE / HAMZA BELOW collapse to bare alef
    for mark in ("ٓ", "ٔ", "ٕ"):
        assert normalize_arabic("ا" + mark + "ب", normalize_alef=True) == "اب"
    # a run of marks collapses in one pass
    assert normalize_arabic("آٔ", normalize_alef=True) == "ا"
    # separated by a diacritic that is removed in the same call
    assert normalize_arabic("آَ", normalize_alef=True) == "ا"
    # untouched when alef normalization is off
    assert normalize_arabic("آ") == "آ"


def test_alef_maksura():
    assert normalize_arabic("على مستشفى", normalize_alef_maksura=True) == "علي مستشفي"
    assert normalize_arabic("على مستشفى") == "على مستشفى"


def test_yeh():
    assert normalize_arabic("فارسی", normalize_yeh=True) == "فارسي"
    assert normalize_arabic("فارسی") == "فارسی"
    # Arabic yeh and alef maksura are not touched by normalize_yeh
    assert normalize_arabic("يى", normalize_yeh=True) == "يى"


def test_teh_marbuta():
    assert normalize_arabic("مدرسة", normalize_teh_marbuta=True) == "مدرسه"
    assert normalize_arabic("مدرسة") == "مدرسة"


def test_hamza_carriers_are_never_changed():
    text = "مؤمن شاطئ سماء"
    assert (
        normalize_arabic(
            text,
            normalize_alef=True,
            normalize_alef_maksura=True,
            normalize_yeh=True,
            normalize_teh_marbuta=True,
        )
        == text
    )


def test_punctuation_modes():
    raw = "نعم، لا؛ ماذا؟ ٪ ۔"
    assert normalize_arabic(raw) == raw
    assert normalize_arabic(raw, punctuation="keep") == raw
    assert normalize_arabic("نعم، لا؛ ماذا؟", punctuation="remove") == "نعم لا ماذا"
    assert normalize_arabic("نعم، لا؛ ماذا؟", punctuation="latin") == "نعم, لا; ماذا?"
    assert normalize_arabic("٪ ۔ ٫ ٬", punctuation="latin") == "% . . ,"
    assert normalize_arabic("٪ ۔ ٫ ٬", punctuation="remove") == "   "


def test_latin_punctuation_untouched_by_arabic_punctuation_option():
    assert normalize_arabic("a, b; c? d.", punctuation="remove") == "a, b; c? d."


def test_digits():
    raw = "٠١٢٣٤٥٦٧٨٩ ۰۱۲۳۴۵۶۷۸۹ 0123"
    assert normalize_arabic(raw) == raw
    assert normalize_arabic(raw, digits="western") == "0123456789 0123456789 0123"


def test_mixed_script_preserved():
    assert normalize_arabic("Hello مَرْحَبًا World") == "Hello مرحبا World"
    assert normalize_arabic("Привет 你好 مَ") == "Привет 你好 م"


def test_emoji_and_non_arabic_combining_marks_preserved():
    assert normalize_arabic("😀مَرْحَبًا😀") == "😀مرحبا😀"
    assert normalize_arabic("é مَ") == "é م"
    assert normalize_arabic("👨‍👩‍👧 مَ") == "👨‍👩‍👧 م"


def test_nfc_and_nfd_are_not_implicitly_normalized():
    # Hamza-above is outside the configured diacritic set; without alef
    # normalization, NFC and NFD spellings remain distinct and unchanged.
    nfc = "أ"
    nfd = "ا\u0654"
    assert normalize_arabic(nfc) == nfc
    assert normalize_arabic(nfd) == nfd
    assert normalize_arabic(nfc) != normalize_arabic(nfd)


def test_all_options_together():
    raw = "أَحْمَدُ في المَدْرَسَةِ، على ٱلْجِسْرِ ١٢٣"
    out = normalize_arabic(
        raw,
        normalize_alef=True,
        normalize_alef_maksura=True,
        normalize_teh_marbuta=True,
        punctuation="latin",
        digits="western",
    )
    assert out == "احمد في المدرسه, علي الجسر 123"


def test_input_not_modified_and_returns_str():
    raw = "مَ"
    out = normalize_arabic(raw)
    assert raw == "مَ"
    assert type(out) is str


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"normalize_alef": True},
        {"punctuation": "latin", "digits": "western"},
        {
            "normalize_alef": True,
            "normalize_alef_maksura": True,
            "normalize_yeh": True,
            "normalize_teh_marbuta": True,
            "punctuation": "remove",
        },
    ],
)
def test_idempotent_on_sample(kwargs):
    raw = "أَهْلًا بِكُمْ يا ٱلْأَصْدِقَاءُ، فارسی على مدرسة ــ آ ٣٫١٤"
    once = normalize_arabic(raw, **kwargs)
    assert normalize_arabic(once, **kwargs) == once


@pytest.mark.parametrize(
    "kwargs",
    [
        {"remove_diacritics": 1},
        {"remove_tatweel": "yes"},
        {"normalize_alef": None},
        {"normalize_alef_maksura": 0},
        {"normalize_yeh": "no"},
        {"normalize_teh_marbuta": 1.0},
    ],
)
def test_flags_must_be_bool(kwargs):
    with pytest.raises(AzTextTypeError):
        normalize_arabic("مَ", **kwargs)


def test_invalid_choices():
    with pytest.raises(AzTextValueError, match="punctuation must be one of"):
        normalize_arabic("x", punctuation="strip")  # type: ignore[arg-type]
    with pytest.raises(AzTextValueError, match="digits must be one of"):
        normalize_arabic("x", digits="arabic")  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [None, b"abc", 5, ["a"]])
def test_invalid_text_type(bad):
    with pytest.raises(AzTextTypeError):
        normalize_arabic(bad)


def test_positional_options_are_rejected():
    with pytest.raises(TypeError):
        normalize_arabic("x", True)  # type: ignore[misc]
