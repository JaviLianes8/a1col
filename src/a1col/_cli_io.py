"""Handle console encodings and downstream readers ending a pipeline early."""

from __future__ import annotations

import errno
import io
import os
import sys
from typing import TextIO


def configure_encoding(stream: TextIO) -> None:
    if isinstance(stream, io.TextIOWrapper):
        stream.reconfigure(errors="backslashreplace")


def close_pipe(stream: TextIO, error: OSError) -> None:
    if not isinstance(error, BrokenPipeError) and not (
        sys.platform == "win32" and error.errno == errno.EINVAL
    ):
        raise error
    destination = stream.fileno()
    null = os.open(os.devnull, os.O_WRONLY)
    try:
        os.dup2(null, destination)
    finally:
        os.close(null)


def report_error(message: str) -> None:
    try:
        print(f"a1col: error: {message}", file=sys.stderr, flush=True)
    except OSError as exc:
        close_pipe(sys.stderr, exc)
