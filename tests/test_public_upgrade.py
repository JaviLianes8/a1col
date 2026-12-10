from __future__ import annotations

import json
import os
import subprocess
import sys
import venv
from pathlib import Path

import pytest

_WHEEL_HASH = "1c2d7a0f58dd18939c4b73135e29736eecc8529239bbd381aec58e522783d030"
_CHECK = r"""
import inspect
import json
import pickle
import sys
from pathlib import Path
import a1col as a

assert str(Path(a.__file__).resolve()).startswith(str(Path(sys.prefix).resolve()))
api = {}
for name in sorted(a.__all__):
    value = getattr(a, name)
    try:
        contract = str(inspect.signature(value))
    except (ValueError, TypeError):
        contract = type(value).__name__
    methods = {}
    if name in {"CellRef", "RangeRef", "RowSpan", "ColumnSpan", "SheetLimits"}:
        for member in dir(value):
            if member.startswith("_"):
                continue
            entry = getattr(value, member)
            if callable(entry):
                methods[member] = str(inspect.signature(entry))
    api[name] = [contract, methods]

state = [
    a.CellRef.parse("'Public fixture'!$B$3"),
    a.RangeRef.parse("C7:A3"), a.ColumnSpan.parse("$D:B"), a.RowSpan.parse("3:$1"),
    a.SheetLimits("Fixture", 40, 100),
    a.InvalidReferenceError("synthetic"),
]
f = Path(sys.argv[1])
if sys.argv[2] == "old":
    for p in range(pickle.HIGHEST_PROTOCOL + 1):
        (f / f"state-{p}.pickle").write_bytes(pickle.dumps(state, p))
else:
    for p in range(pickle.HIGHEST_PROTOCOL + 1):
        result = pickle.loads((f / f"state-{p}.pickle").read_bytes())
        assert result[:-1] == state[:-1]
        assert type(result[-1]) is type(state[-1]) and result[-1].args == state[-1].args
assert a.a1_to_r1c1("A1:$C$3", "B2") == "R[-1]C[-1]:R3C3"
assert a.r1c1_to_a1("C[1]:C3", "B2") == "C:$C"
print(json.dumps([a.__version__, api]))
"""


def _run(*args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        list(args), cwd=cwd, capture_output=True, text=True, check=True, timeout=120
    )


def test_upgrade_from_pypi_preserves_stable_consumers(tmp_path: Path) -> None:
    if os.environ.get("A1COL_PYPI") != "1":
        pytest.skip("opt in to testing the live PyPI upgrade")
    path = os.environ.get("A1COL_WHEEL")
    assert path is not None, "A1COL_WHEEL is required for the release upgrade test"
    wheel = Path(path).resolve(strict=True)
    env = tmp_path / "consumer"
    venv.create(env, with_pip=True)
    win = sys.platform == "win32"
    bin_dir = env / ("Scripts" if win else "bin")
    python = str(bin_dir / ("python.exe" if win else "python"))
    main = str(bin_dir / ("a1col.exe" if win else "a1col"))
    requirement = tmp_path / "baseline.txt"
    requirement.write_text(f"a1col==0.2.0 --hash=sha256:{_WHEEL_HASH}\n", encoding="ascii")
    _run(
        python,
        "-m",
        "pip",
        "install",
        "--no-deps",
        "--require-hashes",
        "-r",
        str(requirement),
        cwd=tmp_path,
    )
    assert _run(main, "column", "XFD", cwd=tmp_path).stdout == "16384\n"
    old = json.loads(_run(python, "-I", "-c", _CHECK, str(tmp_path), "old", cwd=tmp_path).stdout)
    assert old[0] == "0.2.0"
    _run(
        python,
        "-m",
        "pip",
        "install",
        "--no-index",
        "--no-deps",
        "--upgrade",
        str(wheel),
        cwd=tmp_path,
    )
    _run(python, "-m", "pip", "check", cwd=tmp_path)
    new = json.loads(_run(python, "-I", "-c", _CHECK, str(tmp_path), "new", cwd=tmp_path).stdout)
    assert new[0] == "1.0.0" and new[1] == old[1]
    command = ("parse", "--json", "'Q1 Test'!$B2:D4")
    assert (
        _run(main, *command, cwd=tmp_path).stdout
        == _run(python, "-I", "-m", "a1col", *command, cwd=tmp_path).stdout
    )
