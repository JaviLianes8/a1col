"""Sheet-name quoting and the ``Sheet!Ref`` prefix."""

from __future__ import annotations

import re

from ._errors import InvalidReferenceError
from ._validation import text_value

# A name that may stand unquoted: word characters and dots, not starting with a digit.
_BARE = re.compile(r"[^\W\d][\w.]*")
# Names that would read as a reference if left bare, so they must be quoted.
_LOOKS_A1 = re.compile(r"[A-Za-z]{1,3}[0-9]+", re.ASCII)
_LOOKS_R1C1 = re.compile(r"[Rr][0-9]*([Cc][0-9]*)?|[Cc][0-9]*", re.ASCII)


def _check_name(name: str) -> str:
    name = text_value(name, "sheet name")
    if not name:
        raise InvalidReferenceError("sheet name must not be empty")
    if ":" in name:
        # A colon could be mistaken for a three-dimensional reference.
        raise InvalidReferenceError("3D references are not supported")
    return name


def needs_quotes(name: str) -> bool:
    """Return whether ``name`` has to be wrapped in single quotes before a ``!``.

    A name may stay bare only when it is made of letters, digits, underscores and dots,
    does not start with a digit or a dot, and does not look like a short A1 reference
    (one to three letters, then digits, such as ``AB12``) or an R1C1 reference
    (``R1C1``, ``R``, ``C3``).

    >>> from a1col import needs_quotes
    >>> needs_quotes("My Sheet")
    True
    """
    name = _check_name(name)
    if _BARE.fullmatch(name) is None:
        return True
    return bool(_LOOKS_A1.fullmatch(name) or _LOOKS_R1C1.fullmatch(name))


def quote_sheet_name(name: str) -> str:
    """Return ``name`` ready to sit before ``!``: quoted with ``'`` only when required.

    Embedded single quotes are doubled inside the quotes, so ``It's`` becomes
    ``'It''s'``. A bare-safe name such as ``Sheet1`` is returned unchanged.

    Raises:
        InvalidReferenceError: the name is empty or contains ``:``.

    >>> from a1col import quote_sheet_name
    >>> quote_sheet_name("My Sheet")
    "'My Sheet'"
    """
    name = text_value(name, "sheet name")
    if not needs_quotes(name):
        return name
    return "'" + name.replace("'", "''") + "'"


def split_sheet(text: str) -> tuple[str | None, str]:
    """Split ``"'My Sheet'!A1"`` into ``("My Sheet", "A1")``; no prefix gives ``None``.

    Quoted names have their doubled quotes collapsed. A bare name must be made of
    letters, digits, underscores and dots. Only the part before the first ``!`` outside
    quotes is treated as the sheet; the remainder is returned untouched.

    Raises:
        InvalidReferenceError: an unterminated quote, a quoted name not followed by
            ``!``, an empty name, or a bare name with characters that need quoting.

    >>> from a1col import split_sheet
    >>> split_sheet("Sheet1!A1")
    ('Sheet1', 'A1')
    """
    text = text_value(text, "reference")
    if text.startswith("'"):
        return _split_quoted(text)
    bang = text.find("!")
    if bang < 0:
        return None, text
    name, rest = text[:bang], text[bang + 1 :]
    name = _check_name(name)
    if _BARE.fullmatch(name) is None:
        raise InvalidReferenceError("sheet name must be quoted")
    return name, rest


def _split_quoted(text: str) -> tuple[str, str]:
    chars: list[str] = []
    i = 1
    while i < len(text):
        char = text[i]
        if char == "'":
            if text.startswith("''", i):
                chars.append("'")
                i += 2
                continue
            if not text.startswith("!", i + 1):
                raise InvalidReferenceError("quoted sheet name must be followed by '!'")
            name = "".join(chars)
            _check_name(name)
            return name, text[i + 2 :]
        chars.append(char)
        i += 1
    raise InvalidReferenceError("unterminated quoted sheet name")


def with_sheet_prefix(sheet: str | None, body: str) -> str:
    """Return ``body`` prefixed by the quoted ``sheet`` and ``!``, or alone if no sheet."""
    return body if sheet is None else f"{quote_sheet_name(sheet)}!{body}"


def split_span_pair(text: str, kind: str) -> tuple[str | None, str, str]:
    sheet, body = split_sheet(text)
    parts = body.split(":", 2)
    if len(parts) != 2:
        raise InvalidReferenceError(f"whole {kind} need the form first:last")
    return sheet, parts[0], parts[1]
