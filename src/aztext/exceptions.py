"""Exception types raised by AzText.

All AzText-specific errors derive from :class:`AzTextError`.  Argument type
problems additionally derive from :class:`TypeError` and invalid values from
:class:`ValueError`, so ordinary ``except TypeError`` / ``except ValueError``
handlers keep working.
"""

from __future__ import annotations


class AzTextError(Exception):
    """Base class for every error raised deliberately by AzText."""


class AzTextTypeError(AzTextError, TypeError):
    """An argument has an unsupported type (for example ``bytes`` for ``str``)."""


class AzTextValueError(AzTextError, ValueError):
    """An argument has a valid type but an unsupported value or option."""


class PipelineError(AzTextError):
    """A pipeline step failed; the original exception is chained as ``__cause__``."""
