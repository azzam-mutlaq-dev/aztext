import pytest

from aztext import (
    AzTextTypeError,
    AzTextValueError,
    PipelineError,
    Step,
    TextPipeline,
    clean_text,
    normalize_arabic,
    normalize_english,
    tokenize,
)
from aztext.pipelines import default_steps


def test_default_pipeline(arabic_sample):
    assert TextPipeline().process(arabic_sample) == ["السلام", "عليكم"]
    assert TextPipeline().process("  Hello   WORLD! ") == ["hello", "world"]
    assert TextPipeline().step_names == (
        "clean_text",
        "normalize_arabic",
        "normalize_english",
        "tokenize",
    )
    assert TextPipeline().process("") == []


def test_empty_steps_is_identity():
    p = TextPipeline(steps=[])
    assert p.process("Abc  Def") == "Abc  Def"
    assert len(p) == 0


def test_fluent_composition_and_bound_options():
    p = (
        TextPipeline(steps=[])
        .pipe(clean_text, remove_urls=True)
        .pipe(normalize_english)
        .pipe(tokenize, min_length=3)
    )
    assert p.process("Visit https://example.com NOW or go") == ["visit", "now"]
    assert p.step_names == ("clean_text", "normalize_english", "tokenize")


def test_arabic_options_through_pipe():
    p = TextPipeline([]).pipe(normalize_arabic, normalize_alef=True).pipe(tokenize)
    assert p.process("أَحْمَد إبراهيم") == ["احمد", "ابراهيم"]


def test_pipe_returns_new_pipeline_and_original_unchanged():
    base = TextPipeline(steps=[])
    extended = base.pipe(str.upper, name="upper")
    assert len(base) == 0 and len(extended) == 1
    assert base is not extended
    assert extended.process("abc") == "ABC"


def test_pipe_preserves_an_explicit_empty_step_name():
    pipeline = TextPipeline([]).pipe(str.upper, name="")
    assert pipeline.step_names == ("",)


def test_step_forms():
    p = TextPipeline(
        [
            Step("strip", str.strip),
            ("upper", str.upper),
            str.lower,
        ]
    )
    assert p.step_names == ("strip", "upper", "lower")
    assert p.process("  Ab ") == "ab"
    assert p.steps[0].name == "strip"


@pytest.mark.parametrize("name", [None, ["strip"]])
def test_step_rejects_invalid_name_at_creation(name):
    with pytest.raises(AzTextTypeError, match="name: str and func: callable"):
        Step(name, str.strip)  # type: ignore[arg-type]


def test_step_rejects_non_callable_func_at_creation():
    with pytest.raises(AzTextTypeError, match="name: str and func: callable"):
        Step("strip", "notcallable")  # type: ignore[arg-type]


def test_callable_object_without_name_uses_type_name():
    class Doubler:
        def __call__(self, s):
            return s * 2

    assert TextPipeline([Doubler()]).step_names == ("Doubler",)
    assert TextPipeline([Doubler()]).process("a") == "aa"
    assert TextPipeline([]).pipe(Doubler()).step_names == ("Doubler",)


def test_call_alias_len_repr():
    p = TextPipeline(steps=[("upper", str.upper)])
    assert p("a") == "A"
    assert len(p) == 1
    assert repr(p) == "TextPipeline(steps=['upper'])"


def test_process_many_preserves_order():
    p = TextPipeline()
    assert p.process_many(["A b", "", "C"]) == [["a", "b"], [], ["c"]]
    assert p.process_many(iter(["x"])) == [["x"]]
    with pytest.raises(AzTextTypeError):
        p.process_many("abc")  # type: ignore[arg-type]


def test_step_error_is_wrapped_with_context():
    def boom(_: str) -> str:
        raise ValueError("bad thing")

    p = TextPipeline([Step("first", str.strip), Step("explode", boom)])
    with pytest.raises(
        PipelineError, match="step 'explode' failed: ValueError: bad"
    ) as e:
        p.process("x")
    assert isinstance(e.value.__cause__, ValueError)


def test_errors_inside_library_steps_are_wrapped():
    p = TextPipeline([]).pipe(tokenize).pipe(normalize_english)  # list into str func
    with pytest.raises(PipelineError, match="normalize_english") as e:
        p.process("a b")
    assert isinstance(e.value.__cause__, AzTextTypeError)


def test_input_must_be_str_and_is_not_wrapped():
    with pytest.raises(AzTextTypeError):
        TextPipeline().process(None)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        TextPipeline().process(b"abc")  # type: ignore[arg-type]


def test_construction_errors():
    with pytest.raises(AzTextValueError, match="unique"):
        TextPipeline([str.strip, ("strip", str.upper)])
    with pytest.raises(AzTextTypeError):
        TextPipeline([42])  # type: ignore[list-item]
    with pytest.raises(AzTextTypeError):
        TextPipeline(["strip"])  # type: ignore[list-item]
    with pytest.raises(AzTextTypeError):
        TextPipeline("strip")  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        TextPipeline([("a",)])  # type: ignore[list-item]
    with pytest.raises(AzTextTypeError):
        TextPipeline([(1, str.strip)])  # type: ignore[list-item]
    with pytest.raises(AzTextTypeError):
        TextPipeline([("a", "notcallable")])  # type: ignore[list-item]
    with pytest.raises(AzTextTypeError):
        TextPipeline([]).pipe("nope")  # type: ignore[arg-type]
    with pytest.raises(AzTextValueError):
        TextPipeline([]).pipe(str.strip).pipe(str.strip)


def test_default_steps_returns_fresh_tuple_matching_manual_composition():
    assert default_steps() == default_steps()
    text = " Hello   مَرْحَبًا World! "
    manual = tokenize(normalize_english(normalize_arabic(clean_text(text))))
    assert TextPipeline().process(text) == manual


def test_no_shared_state_between_instances():
    a = TextPipeline()
    b = TextPipeline()
    a.pipe(str.upper, name="x")
    assert b.step_names == TextPipeline().step_names


def test_pipeline_steps_cannot_be_reassigned_or_deleted():
    pipeline = TextPipeline([])
    with pytest.raises(AttributeError, match="immutable"):
        pipeline._steps = ()  # type: ignore[misc]
    with pytest.raises(AttributeError, match="immutable"):
        del pipeline._steps
    with pytest.raises(AttributeError):
        del pipeline.missing
    assert pipeline.steps == ()
