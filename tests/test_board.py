"""Oyun ortamının kuralları: koordinatlar, yerleşimler, atış / isabet / batırma."""

import pytest

from amiral_batti.board import (Board, InvalidShotError, Placement, ShotOutcome, ShotResult, all_placements,
                                cell_to_label, label_to_cell, neighbors)
from amiral_batti.config import CONFIG_6X6, CONFIG_10X10, CONFIGS, GameConfig, get_config


# ------------------------------------------------------------------ koordinatlar
def test_label_round_trip():
    assert cell_to_label((3, 3)) == "D4"
    assert label_to_cell("D4") == (3, 3)
    assert label_to_cell(" j10 ") == (9, 9)
    for r in range(10):
        for c in range(10):
            assert label_to_cell(cell_to_label((r, c))) == (r, c)


@pytest.mark.parametrize("bad", ["", "4D", "D", "D0", "?3", "DD4"])
def test_invalid_labels(bad):
    with pytest.raises(ValueError):
        label_to_cell(bad)


def test_proposal_example_directions():
    # Öneri: D4'ün solu C4, üstü D3, sağı E4, altı D5.
    d4 = label_to_cell("D4")
    up, down, left, right = neighbors(d4, 6)
    assert [cell_to_label(c) for c in (left, up, right, down)] == ["C4", "D3", "E4", "D5"]


def test_neighbors_at_corner():
    assert sorted(neighbors((0, 0), 6)) == [(0, 1), (1, 0)]


# ------------------------------------------------------------------ yerleşimler
def test_placement_cells_and_labels():
    h = Placement(3, 2, 3, True)
    v = Placement(1, 1, 3, False)
    assert h.cells == ((3, 2), (3, 3), (3, 4)) and h.label == "C4-E4"
    assert v.cells == ((1, 1), (2, 1), (3, 1)) and v.label == "B2-B4"
    assert Placement.from_label("C4-E4") == h
    assert Placement.from_label("B4-B2") == v
    assert Placement.from_dict(h.to_dict()) == h
    with pytest.raises(ValueError):
        Placement.from_label("A1-B2")


@pytest.mark.parametrize("n,length", [(6, 2), (6, 3), (8, 4), (10, 5), (3, 3)])
def test_all_placements_count(n, length):
    placements = all_placements(n, length)
    assert len(placements) == 2 * n * (n - length + 1)
    assert len(set(placements)) == len(placements)
    assert all(p.fits(n) for p in placements)


def test_length_one_ship_counted_once():
    assert len(all_placements(4, 1)) == 16


def test_fits():
    assert Placement(0, 4, 2, True).fits(6)
    assert not Placement(0, 5, 2, True).fits(6)
    assert not Placement(5, 0, 2, False).fits(6)


# ------------------------------------------------------------------ yapılandırma
def test_configs_match_proposal():
    assert CONFIGS["6x6"].ship_lengths == (3, 2, 2)
    assert CONFIGS["8x8"].ship_lengths == (4, 3, 3, 2)
    assert CONFIGS["10x10"].ship_lengths == (5, 4, 3, 3, 2)
    assert CONFIG_10X10.total_ship_cells == 17
    assert get_config(6) is CONFIG_6X6 and get_config("6x6") is CONFIG_6X6


def test_invalid_config():
    with pytest.raises(ValueError):
        GameConfig("x", 4, (5,))
    with pytest.raises(ValueError):
        get_config("7x7")


# ------------------------------------------------------------------ tahta ve atış kuralları
def make_board():
    # A1-C1 (yatay 3), E2-E3 (dikey 2)
    return Board(6, [Placement(0, 0, 3, True), Placement(1, 4, 2, False)])


def test_board_rejects_overlap_and_out_of_bounds():
    with pytest.raises(ValueError):
        Board(6, [Placement(0, 0, 3, True), Placement(0, 2, 2, False)])
    with pytest.raises(ValueError):
        Board(6, [Placement(0, 5, 2, True)])


def test_adjacent_ships_allowed():
    Board(6, [Placement(0, 0, 3, True), Placement(1, 0, 3, True)])


def test_miss_hit_sunk():
    board = make_board()
    assert board.fire((5, 5)) == ShotOutcome((5, 5), ShotResult.MISS)
    assert board.fire((0, 0)).result is ShotResult.HIT
    assert board.fire((0, 1)).result is ShotResult.HIT
    outcome = board.fire((0, 2))
    assert outcome.result is ShotResult.SUNK
    assert outcome.sunk_ship == Placement(0, 0, 3, True)
    assert not board.all_sunk
    assert board.fire((1, 4)).result is ShotResult.HIT
    assert board.fire((2, 4)).result is ShotResult.SUNK
    assert board.all_sunk
    assert board.shots_fired == 6


def test_sunk_order_does_not_matter():
    board = make_board()
    assert board.fire((0, 2)).result is ShotResult.HIT
    assert board.fire((0, 0)).result is ShotResult.HIT
    assert board.fire((0, 1)).result is ShotResult.SUNK


def test_repeated_and_out_of_bounds_shots_rejected():
    board = make_board()
    board.fire((3, 3))
    with pytest.raises(InvalidShotError):
        board.fire((3, 3))
    with pytest.raises(InvalidShotError):
        board.fire((6, 0))
    with pytest.raises(InvalidShotError):
        board.fire((-1, 0))


def test_copy_is_fresh():
    board = make_board()
    board.fire((0, 0))
    fresh = board.copy()
    assert fresh.shots_fired == 0 and fresh.placements == board.placements
    assert fresh.fire((0, 0)).result is ShotResult.HIT


def test_outcome_serialization():
    outcome = ShotOutcome((0, 2), ShotResult.SUNK, Placement(0, 0, 3, True))
    assert ShotOutcome.from_dict(outcome.to_dict()) == outcome
    assert "Battı" in outcome.describe()
