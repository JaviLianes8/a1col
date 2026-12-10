from __future__ import annotations

import errno
import sys
from types import SimpleNamespace
from typing import TextIO, cast

import pytest

from a1col._cli_io import close_pipe


def test_a_failed_redirect_closes_its_owned_descriptor(monkeypatch: pytest.MonkeyPatch) -> None:
    closed: list[int] = []

    class Output:
        def fileno(self) -> int:
            return 9

    def redirect(source: int, destination: int) -> None:
        assert (source, destination) == (31, 9)
        raise OSError("synthetic redirect failure")

    fake = SimpleNamespace(
        devnull="<null>", O_WRONLY=1, open=lambda *_args: 31, dup2=redirect, close=closed.append
    )
    monkeypatch.setattr("a1col._cli_io.os", fake)
    with pytest.raises(OSError, match="synthetic redirect failure"):
        close_pipe(cast(TextIO, Output()), BrokenPipeError())
    assert closed == [31]


def test_an_unrelated_io_failure_is_not_swallowed() -> None:
    error = OSError(errno.ENOSPC, "disk full")
    with pytest.raises(OSError) as exc:
        close_pipe(sys.stdout, error)
    assert exc.value is error
