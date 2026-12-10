from __future__ import annotations

from collections.abc import Callable
from typing import cast

import pytest

from a1col import A1Error, CellRef, SheetLimits, index_to_column


class RejectedIndex:
    def __index__(self) -> int:
        raise ValueError("private index marker")


class NormalIndex:
    def __index__(self) -> int:
        return 2


class SignallingIndex:
    def __init__(self, signal: BaseException) -> None:
        self.signal = signal

    def __index__(self) -> int:
        raise self.signal


@pytest.mark.parametrize(
    ("invoke", "error"),
    [
        (index_to_column, TypeError),
        (lambda value: CellRef(value, 3), TypeError),
        (lambda value: SheetLimits("Small", value, 3), A1Error),
        (lambda value: CellRef(2, 3).offset(rows=value), TypeError),
    ],
)
def test_index_hook_error_message_is_fixed(
    invoke: Callable[[int], object], error: type[Exception]
) -> None:
    with pytest.raises(error) as found:
        invoke(cast(int, RejectedIndex()))
    assert "private index marker" not in str(found.value)
    assert found.value.__cause__ is None and found.value.__context__ is None


def test_index_hooks_keep_success() -> None:
    value = cast(int, NormalIndex())
    assert index_to_column(value) == "B"
    assert CellRef(value, 3) == CellRef(2, 3)
    assert SheetLimits("Small", value, 3).max_columns == 2
    assert CellRef(2, 3).offset(rows=value) == CellRef(2, 5)


@pytest.mark.parametrize("signal_type", [MemoryError, KeyboardInterrupt])
@pytest.mark.parametrize(
    "invoke",
    [
        index_to_column,
        lambda value: CellRef(value, 3),
        lambda value: SheetLimits("Small", value, 3),
        lambda value: CellRef(2, 3).offset(rows=value),
    ],
)
def test_index_failure_signals_propagate_unchanged(
    invoke: Callable[[int], object], signal_type: type[BaseException]
) -> None:
    marker = signal_type("synthetic control signal")
    with pytest.raises(signal_type) as found:
        invoke(cast(int, SignallingIndex(marker)))
    assert found.value is marker
