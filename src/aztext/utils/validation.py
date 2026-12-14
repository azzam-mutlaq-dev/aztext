"""Input validation helpers shared by the public API.

Policy (applies to the whole package):

* wrong *type*  -> :class:`~aztext.exceptions.AzTextTypeError` (a ``TypeError``)
* wrong *value* -> :class:`~aztext.exceptions.AzTextValueError` (a ``ValueError``)
* arbitrary objects are never silently converted with ``str()``.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable
from typing import TypeVar

from aztext.exceptions import AzTextTypeError, AzTextValueError

_T = TypeVar("_T", bound=str)


def ensure_str(value: object, name: str = "text") -> str:
    """Return ``value`` unchanged if it is a ``str``; raise otherwise.

    Args:
        value: The object to check.
        name: Argument name used in the error message.

    Raises:
        AzTextTypeError: If ``value`` is not an instance of ``str``.
    """
    if not isinstance(value, str):
        raise AzTextTypeError(f"{name} must be str, not {type(value).__name__}")
    return value


def ensure_bool(value: object, name: str) -> bool:
    """Return ``value`` if it is exactly a ``bool``; raise otherwise.

    Truthy/falsy objects such as ``"false"`` or ``0`` are rejected on purpose so
    that a mistyped option cannot silently enable a transformation.
    """
    if not isinstance(value, bool):
        raise AzTextTypeError(f"{name} must be bool, not {type(value).__name__}")
    return value


def ensure_choice(value: _T, name: str, choices: Collection[str]) -> _T:
    """Return ``value`` if it is one of ``choices``.

    Raises:
        AzTextTypeError: If ``value`` is not a ``str``.
        AzTextValueError: If ``value`` is not in ``choices``.
    """
    ensure_str(value, name)
    if value not in choices:
        allowed = ", ".join(repr(c) for c in sorted(choices))
        raise AzTextValueError(f"{name} must be one of {allowed}; got {value!r}")
    return value


def ensure_int(value: object, name: str, *, minimum: int | None = None) -> int:
    """Validate an integer option.

    ``bool`` is rejected even though it subclasses ``int``.

    Raises:
        AzTextTypeError: If ``value`` is not an ``int``.
        AzTextValueError: If ``value`` is below ``minimum``.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise AzTextTypeError(f"{name} must be int, not {type(value).__name__}")
    if minimum is not None and value < minimum:
        raise AzTextValueError(f"{name} must be >= {minimum}; got {value}")
    return value


def ensure_optional_int(
    value: object, name: str, *, minimum: int | None = None
) -> int | None:
    """Like :func:`ensure_int` but ``None`` is accepted and returned as-is."""
    if value is None:
        return None
    return ensure_int(value, name, minimum=minimum)


def ensure_str_collection(value: object, name: str) -> frozenset[str]:
    """Convert an iterable of strings to a ``frozenset``.

    A bare ``str`` is rejected because iterating it yields characters, which is
    almost never what a caller who passes ``"the"`` as stopwords intends.

    Raises:
        AzTextTypeError: If ``value`` is a bare string, not iterable, or contains
            non-string items.
    """
    if isinstance(value, (str, bytes)):
        raise AzTextTypeError(
            f"{name} must be an iterable of str, not a bare {type(value).__name__}"
        )
    if not isinstance(value, Iterable):
        raise AzTextTypeError(
            f"{name} must be an iterable of str, not {type(value).__name__}"
        )
    items = list(value)
    for item in items:
        if not isinstance(item, str):
            raise AzTextTypeError(
                f"{name} must contain only str items; found {type(item).__name__}"
            )
    return frozenset(items)
