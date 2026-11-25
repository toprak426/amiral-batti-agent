"""Hücre olasılıkları: elle hesaplanmış küçük örnekler ve genel özellikler.

Elle hesaplamaların ayrıntısı: docs/04_olasilik_yontemi.md, "Elle hesaplanan test örnekleri".
"""

import random
from fractions import Fraction as F

import pytest

from amiral_batti.board import Placement, ShotOutcome, ShotResult, label_to_cell
from amiral_batti.config import CONFIG_6X6
from amiral_batti.csp import BacktrackingSolver, BattleshipCSP
from amiral_batti.observation import Observation
from amiral_batti.probability import (NoConsistentLayoutError, cell_probabilities, most_likely_cell,
                                      probability_map)


def pmap_for(size, lengths, misses=(), hits=(), sunk=()):
    csp = BattleshipCSP(size, lengths, misses=misses, hits=hits, sunk_ships=sunk)
    return cell_probabilities(BacktrackingSolver(csp).solutions(), size)


# ------------------------------------------------------------------ elle hesaplanan örnekler
def test_example1_single_ship_empty_3x3():
    """Örnek 1: 3x3, tek 2'lik gemi, hiç atış yok -> 12 yerleşim.
    Köşe 2/12 = 1/6, kenar ortası 3/12 = 1/4, merkez 4/12 = 1/3."""
    pmap = pmap_for(3, (2,))
    assert pmap.total == 12
    assert pmap.fraction((0, 0)) == F(1, 6)
    assert pmap.fraction((0, 1)) == F(1, 4)
    assert pmap.fraction((1, 1)) == F(1, 3)


def test_example2_center_miss():
    """Örnek 2: Örnek 1 + merkez (B2) ıskalama -> 8 yerleşim, merkez dışındaki her hücre 2/8 = 1/4."""
    pmap = pmap_for(3, (2,), misses=[(1, 1)])
    assert pmap.total == 8
    assert pmap.fraction((1, 1)) == 0
    for cell in [(0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), (2, 2)]:
        assert pmap.fraction(cell) == F(1, 4)


def test_example3_proposal_like():
    """Örnek 3 (öneri örneğinin küçük hâli): 4x4, tek 2'lik gemi, B2 isabet, A2 ve B1 ıskalama.
    Gemi yalnızca sağa (C2) ya da aşağı (B3) uzanabilir -> ikisi de 1/2."""
    pmap = pmap_for(4, (2,), misses=[label_to_cell("A2"), label_to_cell("B1")], hits=[label_to_cell("B2")])
    assert pmap.total == 2
    assert pmap.fraction(label_to_cell("C2")) == F(1, 2)
    assert pmap.fraction(label_to_cell("B3")) == F(1, 2)
    assert pmap.fraction(label_to_cell("B2")) == 1


def test_example4_two_ships_uniform():
    """Örnek 4: 3x3, gemiler [3, 2], hiç atış yok -> 36 yerleşim ve her hücre 20/36 = 5/9."""
    pmap = pmap_for(3, (3, 2))
    assert pmap.total == 36
    for r in range(3):
        for c in range(3):
            assert pmap.fraction((r, c)) == F(5, 9)


def test_example5_hits_belong_to_different_ships():
    """Örnek 5: 3x3, iki 2'lik gemi, A1 ve B1 isabet, hiçbiri batmadı.
    A1-B1 tek gemi olamaz (batardı) -> A1'in gemisi A1-A2, B1'inki B1-C1 ya da B1-B2.
    2 yerleşim: A2 = 1, C1 = 1/2, B2 = 1/2."""
    pmap = pmap_for(3, (2, 2), hits=[(0, 0), (0, 1)])
    assert pmap.total == 2
    assert pmap.fraction(label_to_cell("A2")) == 1
    assert pmap.fraction(label_to_cell("C1")) == F(1, 2)
    assert pmap.fraction(label_to_cell("B2")) == F(1, 2)
    assert pmap.fraction(label_to_cell("C2")) == 0


def test_example6_sunk_ship_reveals_rest():
    """Örnek 6: 3x3, gemiler [3, 2]; 2'lik gemi A1-B1 battı, A2 isabet.
    Kalan 3'lük gemi A2'yi kaplamalı; dikey A1-A3 batık A1'den geçtiği için olamaz
    -> tek seçenek yatay A2-C2 (B2 = C2 = 1)."""
    sunk = Placement(0, 0, 2, True)
    pmap = pmap_for(3, (3,), hits=[(0, 0), (0, 1), (1, 0)], sunk=[sunk])
    assert pmap.total == 1
    assert pmap.fraction(label_to_cell("B2")) == 1 and pmap.fraction(label_to_cell("C2")) == 1


def test_proposal_example_on_6x6():
    """Önerideki örnek: 6x6 (3, 2, 2), D4 isabet, C4 ve D3 ıskalama. Simetri nedeniyle E4 = D5.
    F4 de ıskalama olursa yatay 3'lük gemi imkânsızlaşır ve D5 > E4 olur."""
    d4, c4, d3, f4 = (label_to_cell(x) for x in ("D4", "C4", "D3", "F4"))
    symmetric = pmap_for(6, (3, 2, 2), misses=[c4, d3], hits=[d4])
    assert symmetric.fraction(label_to_cell("E4")) == symmetric.fraction(label_to_cell("D5"))
    asymmetric = pmap_for(6, (3, 2, 2), misses=[c4, d3, f4], hits=[d4])
    assert asymmetric.probability(label_to_cell("D5")) > asymmetric.probability(label_to_cell("E4"))


# ------------------------------------------------------------------ genel özellikler
@pytest.mark.parametrize("seed", range(15))
def test_probabilities_sum_to_remaining_ship_cells(seed):
    """Beklenen değerin doğrusallığı: olasılıkların toplamı = batmamış gemilerin toplam uzunluğu."""
    from amiral_batti.board import Board
    from amiral_batti.generator import random_placements

    rng = random.Random(seed)
    board = Board(6, random_placements(6, (3, 2, 2), rng))
    obs = Observation.for_board(board)
    cells = [(r, c) for r in range(6) for c in range(6)]
    rng.shuffle(cells)
    for cell in cells[: rng.randint(0, 20)]:
        obs.apply(board.fire(cell))
        if board.all_sunk:
            break
    if obs.done:
        return
    pmap = probability_map(obs)
    assert pmap.expected_ship_cells() == pytest.approx(sum(obs.remaining_ship_lengths))
    for cell in obs.misses | obs.sunk_cells:
        assert pmap.probability(cell) == 0
    for cell in obs.active_hits:
        assert pmap.probability(cell) == 1
    # Gerçek gemi hücrelerinin olasılığı asla 0 olamaz.
    for placement in board.placements:
        if placement not in obs.sunk_ships:
            for cell in placement.cells:
                assert pmap.probability(cell) > 0


def test_empty_board_symmetry_and_sum():
    pmap = pmap_for(6, CONFIG_6X6.ship_lengths)
    assert pmap.expected_ship_cells() == pytest.approx(7)
    grid = pmap.grid()
    for r in range(6):
        for c in range(6):
            assert grid[r][c] == pytest.approx(grid[c][r])          # köşegen simetrisi
            assert grid[r][c] == pytest.approx(grid[5 - r][c])      # yatay eksen simetrisi
    assert pmap.probability((0, 0)) < pmap.probability((2, 2))      # merkez kenardan olası


def test_most_likely_cell_skips_shot_cells():
    obs = Observation(4, (2,))
    obs.apply(ShotOutcome(label_to_cell("A2"), ShotResult.MISS))
    obs.apply(ShotOutcome(label_to_cell("B1"), ShotResult.MISS))
    obs.apply(ShotOutcome(label_to_cell("B2"), ShotResult.HIT))
    pmap = probability_map(obs)
    assert most_likely_cell(pmap, obs) in {label_to_cell("C2"), label_to_cell("B3")}
    assert most_likely_cell(pmap, obs, random.Random(0)) in {label_to_cell("C2"), label_to_cell("B3")}


def test_no_consistent_layout():
    with pytest.raises(NoConsistentLayoutError):
        cell_probabilities([], 3)
    with pytest.raises(NoConsistentLayoutError):
        pmap_for(3, (2,), hits=[(0, 0), (0, 1)])   # tek gemi bu iki isabeti batmadan kaplayamaz


def test_text_rendering():
    obs = Observation(3, (2,))
    obs.apply(ShotOutcome((1, 1), ShotResult.MISS))
    text = probability_map(obs).to_text(obs)
    assert "0.25" in text and "o" in text
