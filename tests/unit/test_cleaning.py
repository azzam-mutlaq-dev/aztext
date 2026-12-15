import pytest

from aztext import AzTextTypeError, clean_text


def test_default_collapses_whitespace():
    assert clean_text("Hello   World") == "Hello World"
    assert clean_text("  a \t b  ") == "a b"
    assert clean_text("a  b") == "a b"
    assert clean_text("") == ""
    assert clean_text("  \n\t ") == ""


def test_default_preserves_content(arabic_sample):
    assert clean_text(arabic_sample) == arabic_sample
    assert clean_text("a 😀 é https://x.com <b>t</b> 12, ok.") == (
        "a 😀 é https://x.com <b>t</b> 12, ok."
    )


def test_nfc_and_nfd_are_not_implicitly_normalized():
    nfc = "é"
    nfd = "e\u0301"
    assert clean_text(nfc) == nfc
    assert clean_text(nfd) == nfd
    assert clean_text(nfc) != clean_text(nfd)


def test_newline_normalization():
    assert clean_text("a\r\nb\rc") == "a\nb\nc"
    assert clean_text("a b\x85c") == "a\nb\nc"
    assert clean_text("a b") == "a\n\nb"


def test_blank_lines_and_line_edges():
    assert clean_text("a\n\n\n\nb") == "a\n\nb"
    assert clean_text("a  \n  b") == "a\nb"
    assert clean_text("\n\na\n\n") == "a"
    assert clean_text("a\n \n \n b") == "a\n\nb"


def test_flags_off():
    assert clean_text("a  b", collapse_whitespace=False) == "a  b"
    assert (
        clean_text("a\r\nb", normalize_newlines=False, collapse_whitespace=False)
        == "a\r\nb"
    )
    # without newline normalization, collapsing treats CR as horizontal space
    assert clean_text("a\r\nb", normalize_newlines=False) == "a\nb"


def test_remove_urls_keeps_sentence_punctuation():
    raw = "Visit https://example.com/path?x=1, or www.test.org."
    assert clean_text(raw, remove_urls=True) == "Visit , or ."


@pytest.mark.parametrize(
    "url",
    [
        "http://a.b",
        "https://a.b/c?d=e&f=g#h",
        "ftp://files.example.com/x.zip",
        "www.example.com",
        "https://مثال.com/صفحة",
    ],
)
def test_remove_urls_variants(url):
    assert clean_text(f"see {url} now", remove_urls=True) == "see now"


def test_urls_not_removed_by_default_and_not_inside_words():
    assert clean_text("see http://a.b") == "see http://a.b"
    assert clean_text("xhttp://a.b", remove_urls=True) == "xhttp://a.b"
    assert clean_text("awww.b.c", remove_urls=True) == "awww.b.c"


def test_url_stops_at_angle_bracket_and_quote():
    assert (
        clean_text('<a href="http://a.b">t</a>', remove_urls=True)
        == '<a href=" ">t</a>'
    )
    assert clean_text("(http://a.b)", remove_urls=True) == "( )"


def test_remove_emails():
    assert clean_text("Mail me: a.b+c@example.co.uk now", remove_emails=True) == (
        "Mail me: now"
    )
    assert clean_text("x@y", remove_emails=True) == "x@y"  # no dot in domain
    assert clean_text("a@b.com.", remove_emails=True) == "."
    assert clean_text("أحمد@مثال.com", remove_emails=True) == ""
    assert clean_text("mail a@b.com", remove_emails=False) == "mail a@b.com"


def test_remove_html_tags():
    assert clean_text("<p>Hello <b>world</b></p>", remove_html_tags=True) == (
        "Hello world"
    )
    assert clean_text("line1<br/>line2", remove_html_tags=True) == "line1 line2"
    assert clean_text('<a href="x">link</a>', remove_html_tags=True) == "link"
    assert clean_text("<!DOCTYPE html><p>x</p>", remove_html_tags=True) == "x"
    assert clean_text("a<!-- hidden -->b", remove_html_tags=True) == "a b"
    assert clean_text("a<!-- x --><!-- y -->b", remove_html_tags=True) == "a b"


def test_html_removal_is_not_sanitization():
    # Script *content* survives; only the tags are removed.
    assert clean_text("<script>alert(1)</script>", remove_html_tags=True) == "alert(1)"
    # Entities are not decoded.
    assert clean_text("&lt;b&gt; &amp;", remove_html_tags=True) == "&lt;b&gt; &amp;"
    # Documented false positive: a comparison that looks like a tag is removed.
    assert clean_text("a<b and c>d", remove_html_tags=True) == "a d"


def test_html_edge_shapes_left_alone():
    assert clean_text("1 < 2 and 3 > 2", remove_html_tags=True) == "1 < 2 and 3 > 2"
    assert (
        clean_text("a<!-- unterminated", remove_html_tags=True) == "a<!-- unterminated"
    )
    assert clean_text("<<b>>", remove_html_tags=True) == "< >"
    assert clean_text("<b", remove_html_tags=True) == "<b"


def test_remove_numbers():
    raw = "Order 66 costs 3.14 or ٣٫١٤ and 1,000 units ۱۲۳"
    assert clean_text(raw, remove_numbers=True) == "Order costs or and units"
    assert clean_text("abc123def", remove_numbers=True) == "abcdef"
    assert clean_text("x²", remove_numbers=True) == "x²"  # superscripts are not Nd


def test_remove_punctuation():
    assert (
        clean_text("Hello, world! مرحبا، يا عالم؟", remove_punctuation=True)
        == "Hello world مرحبا يا عالم"
    )
    assert clean_text("a+b=c $ 😀", remove_punctuation=True) == "a+b=c $ 😀"
    assert clean_text("don't", remove_punctuation=True) == "dont"


def test_combined_options_order():
    raw = "Contact: <b>bob@x.org</b> at https://x.org/a, 555-1234!"
    out = clean_text(
        raw,
        remove_html_tags=True,
        remove_urls=True,
        remove_emails=True,
        remove_numbers=True,
        remove_punctuation=True,
    )
    assert out == "Contact at"


def test_idempotent_default_on_sample():
    raw = " a \r\n\r\n\r\n b\t\tc   d "
    once = clean_text(raw)
    assert clean_text(once) == once


@pytest.mark.parametrize(
    "name",
    [
        "remove_urls",
        "remove_emails",
        "remove_html_tags",
        "remove_punctuation",
        "remove_numbers",
        "normalize_newlines",
        "collapse_whitespace",
    ],
)
def test_flags_must_be_bool(name):
    with pytest.raises(AzTextTypeError, match=name):
        clean_text("x", **{name: 1})


@pytest.mark.parametrize("bad", [None, b"x", 3])
def test_invalid_text(bad):
    with pytest.raises(AzTextTypeError):
        clean_text(bad)
