"""Check input without echoing caller data or invoking string overrides."""

from __future__ import annotations

import operator

from ._errors import OutOfBoundsError

# Both axis formats and a whole rectangle's cell count fit below CPython's
# minimum configurable decimal conversion threshold of 640 digits.
AXIS_DIGITS = 300
AXIS_MAX = 10**AXIS_DIGITS - 1


def text_value(value: str, label: str) -> str:
    if not issubclass(type(value), str):
        raise TypeError(f"{label} must be a str")
    return str.__str__(value)


def int_value(value: int, label: str, *, allow_bool: bool = False) -> int:
    if type(value) is bool and not allow_bool:
        raise TypeError(f"{label} must be an integer, not bool")
    try:
        return operator.index(value)
    except MemoryError:
        raise
    except Exception:
        # The hook belongs to the caller. Build the public error outside its
        # exception context rather than keeping its message or traceback.
        pass
    raise TypeError(f"{label} must be an integer")


def require_bool(value: bool, label: str) -> None:
    if type(value) is not bool:
        raise TypeError(f"{label} must be bool")


def check_capacity(value: int, label: str) -> int:
    if value > AXIS_MAX:
        raise OutOfBoundsError(f"{label} exceeds the coordinate size limit")
    return value


def decimal_value(text: str, label: str) -> int:
    if len(text) - text.startswith("-") > AXIS_DIGITS:
        raise OutOfBoundsError(f"{label} exceeds the coordinate size limit")
    return int(text)


def axis_delta(text: str) -> int:
    if len(text.strip()) > AXIS_DIGITS + 1:
        raise OutOfBoundsError("offset exceeds the coordinate size limit")
    value = int(text)
    if abs(value) > AXIS_MAX:
        raise OutOfBoundsError("offset exceeds the coordinate size limit")
    return value
