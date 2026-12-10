from __future__ import annotations

import errno
import io
import sys
from types import SimpleNamespace
from typing import TextIO, cast

import pytest

from a1col import CellRef
from a1col._cli import main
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


def test_a_closed_by_row_writer_stops_before_materializing_the_row(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[tuple[int, int]] = []
    writes: list[str] = []
    pipes: list[OSError] = []

    class FirstWrite:
        def write(self, text: str) -> int:
            writes.append(text)
            raise BrokenPipeError

    def counted(column: int, row: int, *, sheet: str | None = None) -> CellRef:
        seen.append((column, row))
        return CellRef(column, row, sheet=sheet)

    output = FirstWrite()

    def legacy_print(*items: str, end: str = "\n") -> None:
        output.write(" ".join(items) + end)

    monkeypatch.setattr("a1col._cli.print", legacy_print, raising=False)
    monkeypatch.setattr("a1col._grid.CellRef", counted)
    monkeypatch.setattr("a1col._cli.sys", SimpleNamespace(stdout=output, stderr=io.StringIO()))
    monkeypatch.setattr("a1col._cli.close_pipe", lambda _output, error: pipes.append(error))
    assert main(["cells", "--by-row", "A1:IV2"]) == 0
    assert seen == [(1, 1)]
    assert writes == ["A1\t"]
    assert len(pipes) == 1 and isinstance(pipes[0], BrokenPipeError)
