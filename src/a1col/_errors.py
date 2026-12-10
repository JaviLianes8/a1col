"""Typed errors raised by a1col. Every one of them is a ``ValueError``."""

from __future__ import annotations


class A1Error(ValueError):
    """Base class for invalid reference data or grid dimensions.

    It subclasses ``ValueError`` so code written against the original API, which raised
    plain ``ValueError``, keeps catching data errors.

    >>> from a1col import A1Error
    >>> issubclass(A1Error, ValueError)
    True
    """


class InvalidReferenceError(A1Error):
    """Text that is not a valid reference: bad syntax, a bad sheet name, mixed kinds.

    >>> from a1col import InvalidReferenceError, A1Error
    >>> issubclass(InvalidReferenceError, A1Error)
    True
    """


class InvalidColumnError(InvalidReferenceError):
    """Text that is not valid column letters (``""``, ``"$"``, ``"A1"``, ``"Ä"``).

    >>> from a1col import InvalidColumnError, InvalidReferenceError
    >>> issubclass(InvalidColumnError, InvalidReferenceError)
    True
    """


class InvalidRowError(InvalidReferenceError):
    """Text that is not a valid row number (``""``, ``"0"``, ``"01"``, ``"1.5"``).

    >>> from a1col import InvalidRowError, InvalidReferenceError
    >>> issubclass(InvalidRowError, InvalidReferenceError)
    True
    """


class OutOfBoundsError(A1Error):
    """A column or row number below one, or beyond the configured ``SheetLimits``.

    >>> from a1col import OutOfBoundsError, A1Error
    >>> issubclass(OutOfBoundsError, A1Error)
    True
    """
