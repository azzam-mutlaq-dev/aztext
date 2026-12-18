"""Composable text-processing pipelines with an immutable step sequence.

A :class:`TextPipeline` is an ordered tuple of named steps.  Each step is a
callable receiving the previous step's output (the first step receives the input
string).  Steps run strictly in order; there is no global state and
``process`` never mutates the pipeline structure.  Callables and objects captured
by them are not deep-frozen; callers must synchronize mutable callable state when
sharing a pipeline between threads.

``TextPipeline()`` with no arguments uses :func:`default_steps`:
``clean_text`` -> ``normalize_arabic`` -> ``normalize_english`` -> ``tokenize``
(all with their default options), which returns a ``list[str]`` of tokens.
Pass ``steps=[]`` for an identity pipeline.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from functools import partial
from typing import Any

from aztext.cleaning.cleaner import clean_text
from aztext.exceptions import AzTextTypeError, AzTextValueError, PipelineError
from aztext.normalization.arabic import normalize_arabic
from aztext.normalization.english import normalize_english
from aztext.tokenization.tokenizer import tokenize
from aztext.utils.validation import ensure_str


def _validate_step(step: Step) -> Step:
    if not isinstance(step.name, str) or not callable(step.func):
        raise AzTextTypeError("a step must have name: str and func: callable")
    return step


@dataclass(frozen=True)
class Step:
    """A named pipeline step."""

    name: str
    func: Callable[[Any], Any]

    def __post_init__(self) -> None:
        """Reject invalid step fields immediately."""
        _validate_step(self)


StepLike = Step | Callable[[Any], Any] | tuple[str, Callable[[Any], Any]]


def _as_step(item: object) -> Step:
    if isinstance(item, Step):
        step = item
    elif isinstance(item, tuple):
        if len(item) != 2 or not isinstance(item[0], str) or not callable(item[1]):
            raise AzTextTypeError("a step tuple must be (name: str, callable)")
        step = Step(item[0], item[1])
    elif callable(item):
        step = Step(getattr(item, "__name__", type(item).__name__), item)
    else:
        raise AzTextTypeError(
            f"pipeline steps must be Step, (name, callable) or callable, "
            f"not {type(item).__name__}"
        )
    return _validate_step(step)


def default_steps() -> tuple[Step, ...]:
    """Return the steps used by ``TextPipeline()`` (a fresh tuple each call)."""
    return (
        Step("clean_text", clean_text),
        Step("normalize_arabic", normalize_arabic),
        Step("normalize_english", normalize_english),
        Step("tokenize", tokenize),
    )


class TextPipeline:
    """A structurally immutable sequence of text-processing steps.

    The stored step tuple cannot be reassigned through the public interface.
    This is shallow immutability: callables, bound options, and external state
    used by those callables may remain mutable.

    Example:
        >>> pipe = (
        ...     TextPipeline(steps=[])
        ...     .pipe(clean_text, remove_urls=True)
        ...     .pipe(normalize_english)
        ...     .pipe(tokenize)
        ... )
        >>> pipe.process("Visit https://example.com NOW")
        ['visit', 'now']
    """

    __slots__ = ("_steps",)

    def __setattr__(self, name: str, value: object) -> None:
        """Prevent replacing the stored steps after construction."""
        if name == "_steps" and hasattr(self, "_steps"):
            raise AttributeError("TextPipeline is immutable")
        object.__setattr__(self, name, value)

    def __delattr__(self, name: str) -> None:
        """Prevent deleting the stored steps."""
        if name == "_steps":
            raise AttributeError("TextPipeline is immutable")
        object.__delattr__(self, name)

    def __init__(self, steps: Iterable[StepLike] | None = None) -> None:
        """Create a pipeline.

        Args:
            steps: Steps to run in order.  ``None`` selects :func:`default_steps`;
                an empty iterable gives an identity pipeline.

        Raises:
            AzTextTypeError: If an item is not a valid step.
            AzTextValueError: If two steps share a name.
        """
        if steps is None:
            built = default_steps()
        else:
            raw: object = steps
            if isinstance(raw, (str, bytes)):
                raise AzTextTypeError("steps must be an iterable of steps, not a str")
            built = tuple(_as_step(s) for s in steps)
        names = [s.name for s in built]
        if len(set(names)) != len(names):
            raise AzTextValueError(f"step names must be unique; got {names}")
        self._steps = built

    @property
    def steps(self) -> tuple[Step, ...]:
        """The steps, in execution order."""
        return self._steps

    @property
    def step_names(self) -> tuple[str, ...]:
        """Names of the steps, in execution order."""
        return tuple(s.name for s in self._steps)

    def pipe(
        self,
        func: Callable[..., Any],
        *,
        name: str | None = None,
        **options: Any,
    ) -> TextPipeline:
        """Return a **new** pipeline with ``func`` appended.

        Args:
            func: Callable taking the previous output as first positional
                argument.
            name: Step name (defaults to ``func.__name__``); must be unique.
            **options: Keyword arguments bound to ``func`` for this step.
        """
        if not callable(func):
            raise AzTextTypeError(f"func must be callable, not {type(func).__name__}")
        bound: Callable[[Any], Any] = partial(func, **options) if options else func
        step_name = (
            name
            if name is not None
            else str(getattr(func, "__name__", type(func).__name__))
        )
        return TextPipeline((*self._steps, Step(step_name, bound)))

    def process(self, text: str) -> Any:
        """Run ``text`` through every step and return the final output.

        Raises:
            AzTextTypeError: If ``text`` is not a ``str``.
            PipelineError: If a step raises; the original error is chained as
                ``__cause__`` and the message names the failing step.
        """
        value: Any = ensure_str(text)
        for step in self._steps:
            try:
                value = step.func(value)
            except Exception as exc:
                raise PipelineError(
                    f"step {step.name!r} failed: {type(exc).__name__}: {exc}"
                ) from exc
        return value

    def process_many(self, texts: Iterable[str]) -> list[Any]:
        """Run :meth:`process` on each text, preserving order."""
        raw: object = texts
        if isinstance(raw, (str, bytes)):
            raise AzTextTypeError("texts must be an iterable of str, not a bare str")
        return [self.process(t) for t in texts]

    def __call__(self, text: str) -> Any:
        """Alias for :meth:`process`."""
        return self.process(text)

    def __len__(self) -> int:
        """Number of steps."""
        return len(self._steps)

    def __repr__(self) -> str:
        """Readable representation listing step names."""
        return f"TextPipeline(steps={list(self.step_names)!r})"
