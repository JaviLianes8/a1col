from __future__ import annotations

import random
from itertools import product

import pytest

from a1col import (
    A1Error,
    CellRef,
    RangeRef,
    a1_to_r1c1,
    column_to_index,
    index_to_column,
    parse_ref,
    r1c1_to_a1,
)


@pytest.mark.parametrize("seed", [87, 294, 20261210])
def test_seeded_ground_truth_columns_and_geometry(seed: int) -> None:
    rng = random.Random(seed)
    for _ in range(300):
        letters = "".join(rng.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ", k=rng.randrange(1, 50)))
        number = sum((ord(c) - 64) * 26**i for i, c in enumerate(reversed(letters)))
        assert column_to_index(letters) == number
        assert index_to_column(number) == letters
        cols, rows = sorted(rng.sample(range(1, 20), 2)), sorted(rng.sample(range(1, 20), 2))
        points = list(product(range(rows[0], rows[1] + 1), range(cols[0], cols[1] + 1)))
        bound = RangeRef(CellRef(cols[1], rows[0]), CellRef(cols[0], rows[1]))
        assert [(cell.row, cell.column) for cell in bound] == points


@pytest.mark.parametrize("seed", [87, 294, 20261210])
def test_seeded_r1c1_offsets_and_round_trips(seed: int) -> None:
    rng = random.Random(seed)
    for _ in range(350):
        anchor_col, anchor_row = rng.choices(range(1, 800), k=2)
        anchor = CellRef(anchor_col, anchor_row)
        col, row = rng.choices(range(1, 2000), k=2)
        abs_col, abs_row = bool(rng.getrandbits(1)), bool(rng.getrandbits(1))
        cell = CellRef(col, row, abs_col, abs_row, rng.choice([None, "Q1", "It's a !"]))
        expect_row = (
            f"R{row}" if abs_row else "R" if row == anchor.row else f"R[{row - anchor.row}]"
        )
        expect_col = (
            f"C{col}" if abs_col else "C" if col == anchor.column else f"C[{col - anchor.column}]"
        )
        actual = a1_to_r1c1(str(cell), anchor)
        assert actual.endswith(expect_row + expect_col)
        assert r1c1_to_a1(actual, anchor) == str(cell)


def test_hostile_lexical_inputs_only_raise_typed_errors() -> None:
    rng = random.Random(20261210)
    alphabet = "AaaZ01$':!\x00.\u212a\u0130\u0131\ud800\u2028\u0301? -[]\u0660"
    for _ in range(2500):
        text = "".join(rng.choices(alphabet, k=rng.randrange(64)))
        for run in (parse_ref, r1c1_to_a1):
            try:
                run(text)
            except A1Error as exc:
                assert len(str(exc)) <= 100
