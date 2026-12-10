from __future__ import annotations

import ast
import doctest
import importlib
import re
import shlex
from pathlib import Path

import pytest

import a1col
from a1col._cli import EXAMPLES, main

_ROOT = Path(__file__).resolve().parents[1]
_SOURCE = _ROOT / "src/a1col"
_FENCE = chr(96) * 3


def _script(text: str, source: str) -> None:
    runner = doctest.DocTestRunner()
    runner.run(doctest.DocTestParser().get_doctest(text, {}, source, source, 0))
    assert runner.tries > 0 and runner.failures == 0


@pytest.mark.parametrize("name", ["README.md", "GUIDE.md"])
def test_document_python_examples(name: str) -> None:
    source = (_ROOT / name).read_text(encoding="utf-8")
    examples = re.findall(_FENCE + r"pycon\n(.*?)\n" + _FENCE, source, flags=re.S)
    assert examples
    for i, example in enumerate(examples):
        _script(example, f"{name}:{i}")


def test_every_public_name_has_a_working_example() -> None:
    seen: set[str] = set()
    for path in sorted(_SOURCE.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=path.name)
        for i, node in enumerate(tree.body):
            text: str | None = None
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
                symbol = node.name
                text = ast.get_docstring(node)
            elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                symbol = node.targets[0].id
                after = tree.body[i + 1] if i + 1 < len(tree.body) else None
                if (
                    isinstance(after, ast.Expr)
                    and isinstance(after.value, ast.Constant)
                    and isinstance(after.value.value, str)
                ):
                    text = after.value.value
            else:
                continue
            if symbol not in a1col.__all__:
                continue
            assert text and ">>> from a1col import " in text
            if symbol in {"column_to_index", "index_to_column", "index0_to_column"}:
                assert "300-digit coordinate limit" in text
            _script(text, symbol)
            seen.add(symbol)
    assert seen == set(a1col.__all__)


def test_module_docstrings() -> None:
    for path in sorted(_SOURCE.glob("_*.py")):
        module = importlib.import_module(
            "a1col" if path.stem == "__init__" else f"a1col.{path.stem}"
        )
        assert doctest.testmod(module, verbose=False).failed == 0


def test_readme_cli_transcripts(capsys: pytest.CaptureFixture[str]) -> None:
    text = (_ROOT / "README.md").read_text(encoding="utf-8")
    commands = re.findall(r"^\$ (a1col .+)\n((?:(?!^\$ |^" + _FENCE + r").+\n)*)", text, re.M)
    assert len(commands) == 5
    for command, output in commands:
        assert main(shlex.split(command)[1:]) == 0
        captured = capsys.readouterr()
        assert captured.out == output
        assert not captured.err


def test_every_cli_help_example_runs(capsys: pytest.CaptureFixture[str]) -> None:
    for line in EXAMPLES.splitlines():
        if line.strip().startswith("a1col "):
            command = line.split("#", 1)[0].strip()
            status = main(shlex.split(command)[1:])
            assert status == (1 if "IW1" in line else 0)
            captured = capsys.readouterr()
            assert bool(captured.err) == bool(status)


def test_version_and_sdist_policies_are_visible() -> None:
    project = (_ROOT / "pyproject.toml").read_text(encoding="utf-8").split("[project]", 1)[1]
    core = project.split("[project.scripts]", 1)[0]
    version = re.search(r'^version = "([^"]+)"$', core, re.M)
    assert version and version[1] == a1col.__version__
    assert "dependencies = []" in core
    assert 'requires-python = ">=3.10"' in core
    assert 'license = "MIT"' in core
    assert all(f"{key} = " in project for key in ("Homepage", "Source", "Issues", "Changelog"))
    assert "Development Status :: 5 - Production/Stable" in core
    assert 'keywords = ["spreadsheet"' in core
    for minor in range(10, 15):
        assert f"Programming Language :: Python :: 3.{minor}" in core
    readme = (_ROOT / "README.md").read_text(encoding="utf-8")
    assert re.search(r"\]\((?!https://)[^)]+\)", readme) is None
    assert re.search(
        r"^## \[1\.0\.0\] - \d{4}-\d{2}-\d{2}$",
        (_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"),
        re.M,
    )
    for path in _SOURCE.glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert len(text.splitlines()) <= 200, path.name
        assert chr(0x2014) not in text and "\0" not in text
