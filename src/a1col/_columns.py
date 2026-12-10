"""Column-letter and index conversions for A1 notation, one-based and zero-based."""

from __future__ import annotations

from ._errors import InvalidColumnError, OutOfBoundsError
from ._limits import SheetLimits, check_limits
from ._validation import AXIS_DIGITS, check_capacity, int_value, text_value

_A = ord("A")
_ALPHABET = 26


def _letters(column: str) -> str:
    column = text_value(column, "column")
    letters = column[1:] if column.startswith("$") else column
    if not letters or not letters.isascii() or not letters.isalpha():
        raise InvalidColumnError("not a column reference")
    return letters


def _as_index(index: int, base: int) -> int:
    value = int_value(index, "column index", allow_bool=True)
    if value < base:
        raise OutOfBoundsError(f"column index must be at least {base}")
    return value


def is_column(text: str) -> bool:
    """Return whether ``text`` is valid column letters, with an optional leading ``$``.

    This lexical predicate ignores grid and coordinate limits. Anything that is
    not a string or does not contain only ASCII letters after the optional marker is ``False``.

    >>> from a1col import is_column
    >>> is_column("$xfd")
    True
    """
    try:
        _letters(text)
    except (InvalidColumnError, TypeError):
        return False
    return True


def column_to_index(column: str, *, limits: SheetLimits | None = None) -> int:
    """Return the one-based index of a column (``"A"`` is ``1``, ``"AA"`` is ``27``).

    Letters are case-insensitive and a single leading absolute marker (``$``) is allowed.
    With ``limits`` the result must also fit that application's grid.

    Raises:
        InvalidColumnError: the text is empty, a lone ``$``, or not ASCII letters.
        OutOfBoundsError: past the chosen grid or shared 300-digit coordinate limit.

    >>> from a1col import column_to_index
    >>> column_to_index("AA")
    27
    """
    letters = _letters(column)
    if len(letters) > AXIS_DIGITS:
        raise OutOfBoundsError("column exceeds the coordinate size limit")
    index = 0
    for char in letters.upper():
        index = index * _ALPHABET + (ord(char) - _A + 1)
    return check_limits(limits, "column", check_capacity(index, "column"))


def index_to_column(index: int, *, limits: SheetLimits | None = None) -> str:
    """Return the column letters for a one-based index (``1`` is ``"A"``, ``27`` is ``"AA"``).

    Any integer type works, NumPy integers included (anything with ``__index__``).

    Raises:
        OutOfBoundsError: below one, past the chosen grid or past the 300-digit coordinate limit.

    >>> from a1col import index_to_column
    >>> index_to_column(28)
    'AB'
    """
    index = check_limits(limits, "column", check_capacity(_as_index(index, 1), "column"))
    letters = []
    while index > 0:
        index, remainder = divmod(index - 1, _ALPHABET)
        letters.append(chr(_A + remainder))
    return "".join(reversed(letters))


def column_to_index0(column: str, *, limits: SheetLimits | None = None) -> int:
    """Return the zero-based index of a column (``"A"`` is ``0``, ``"AA"`` is ``26``).

    Same rules and errors as :func:`column_to_index`, shifted down by one.

    >>> from a1col import column_to_index0
    >>> column_to_index0("AA")
    26
    """
    return column_to_index(column, limits=limits) - 1


def index0_to_column(index: int, *, limits: SheetLimits | None = None) -> str:
    """Return the column letters for a zero-based index (``0`` is ``"A"``, ``26`` is ``"AA"``).

    Raises:
        OutOfBoundsError: negative or past the chosen grid or shared 300-digit coordinate limit.

    >>> from a1col import index0_to_column
    >>> index0_to_column(26)
    'AA'
    """
    return index_to_column(_as_index(index, 0) + 1, limits=limits)
