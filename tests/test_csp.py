"""CSP modeli ve geri izlemeli çözücü.

Çözücü, kısıtları doğrudan uygulayan bağımsız bir kaba kuvvet (brute force)
sayımıyla karşılaştırılarak doğrulanır.
"""

import itertools
import math
import random
from collections import Counter

import pytest

from amiral_batti.agents import make_agent
from amiral_batti.board import Placement, all_placements, label_to_cell
from amiral_batti.config import CONFIG_6X6
from amiral_batti.csp import BacktrackingSolver, BattleshipCSP
from amiral_batti.game import GameSession
from amiral_batti.generator import generate_board


def brute_force(csp: BattleshipCSP) -> set[frozenset]:
    """Bütün aday atamaları dener; çözümleri sırasız (gemi etiketsiz) küme olarak döndürür."""
    pools = [all_placements(csp.board_size, var.length) for var in csp.variables]
    found = set()
    for combo in itertools.product(*pools):
        if csp.is_solution(combo):
            found.add(frozenset(combo))
    return found


def as_unlabeled(solutions) -> set[frozenset]:
    return {frozenset(s) for s in solutions}


def random_observation_csp(rng: random.Random, size: int, lengths) -> BattleshipCSP:
    """Gerçek bir tahtadan, rastgele sayıda atışla tutarlı bir gözlem üretir."""
    from amiral_batti.board import Board
    from amiral_batti.generator import random_placements
    from amiral_batti.observation import Observation

    board = Board(size, random_placements(size, lengths, rng))
    obs = Observation.for_board(board)
    cells = [(r, c) for r in range(size) for c in range(size)]
    rng.shuffle(cells)
    for cell in cells[: rng.randint(0, size * size // 2)]:
        obs.apply(board.fire(cell))
        if board.all_sunk:
            break
    return BattleshipCSP.from_observation(obs), board


# ------------------------------------------------------------------ model
def test_domains_apply_unary_constraints():
    csp = BattleshipCSP(6, (3, 2, 2), misses=[label_to_cell("C4"), label_to_cell("D3")],
                        hits=[label_to_cell("D4")])
    for var in csp.variables:
        for p in csp.domains[var]:
            assert p.fits(6)
            assert not set(p.cells) & csp.misses
    assert csp.domain_sizes() == {"S1": 36, "S2": 52, "S3": 52}


def test_unsunk_constraint_k6():
    # İki isabet D4-E4 ve tek 2'lik gemi kaldıysa gemi tam D4-E4 olamaz (olsaydı batardı).
    csp = BattleshipCSP(6, (2,), hits=[(3, 3), (3, 4)])
    assert Placement(3, 3, 2, True) not in csp.domains[csp.variables[0]]
    assert BacktrackingSolver(csp).count() == 0


def test_sunk_ships_are_fixed_and_blocked():
    sunk = Placement(0, 0, 2, True)
    csp = BattleshipCSP(6, (3, 2), hits=list(sunk.cells), sunk_ships=[sunk])
    assert csp.active_hits == frozenset()
    for var in csp.variables:
        assert all(not set(p.cells) & set(sunk.cells) for p in csp.domains[var])


def test_inconsistent_inputs_rejected():
    with pytest.raises(ValueError):
        BattleshipCSP(6, (2,), misses=[(0, 0)], hits=[(0, 0)])
    with pytest.raises(ValueError):
        BattleshipCSP(6, (2,), misses=[(0, 0)], sunk_ships=[Placement(0, 0, 2, True)])


def test_describe_mentions_constraints():
    text = BattleshipCSP(6, (3, 2, 2), misses=[(0, 0)]).describe()
    assert "K3" in text and "S1" in text


# ------------------------------------------------------------------ çözücü = kaba kuvvet
def test_empty_6x6_count():
    csp = BattleshipCSP(6, (3, 2, 2))
    with_symmetry = BacktrackingSolver(csp).count()
    labeled = BacktrackingSolver(csp, symmetry_breaking=False).count()
    assert with_symmetry == 56_824
    assert labeled == 2 * with_symmetry           # iki özdeş 2'lik gemi -> 2! etiketli atama


@pytest.mark.parametrize("seed", range(25))
def test_solver_matches_brute_force_random_observations(seed):
    rng = random.Random(seed)
    csp, board = random_observation_csp(rng, 5, (3, 2, 2))
    expected = brute_force(csp)
    solutions = BacktrackingSolver(csp).solve_all()
    assert as_unlabeled(solutions) == expected
    assert len(solutions) == len(expected)          # simetri kırma: her yerleşim bir kez
    assert BacktrackingSolver(csp).count() == len(expected)
    for solution in solutions:
        assert csp.is_solution(solution)
    # Gerçek tahtadaki (henüz batmamış) gemiler mutlaka çözümler arasında olmalı.
    truth = frozenset(p for p in board.placements if p not in csp.sunk_ships)
    assert truth in expected


@pytest.mark.parametrize("options", [
    dict(),
    dict(symmetry_breaking=False),
    dict(forward_checking=False),
    dict(use_mrv=False),
    dict(forward_checking=False, use_mrv=False, symmetry_breaking=False),
])
def test_solver_options_agree(options):
    rng = random.Random(99)
    for _ in range(10):
        csp, _ = random_observation_csp(rng, 5, (3, 2, 2))
        reference = as_unlabeled(BacktrackingSolver(csp).solve_all())
        solutions = BacktrackingSolver(csp, **options).solve_all()
        assert as_unlabeled(solutions) == reference
        # Simetri kırma kapalıysa her yerleşim, özdeş gemilerin k! sıralamasıyla k! kez sayılır.
        factor = 1
        if not options.get("symmetry_breaking", True):
            for count in Counter(var.length for var in csp.variables).values():
                factor *= math.factorial(count)
        assert len(solutions) == factor * len(reference)
        assert BacktrackingSolver(csp, **options).count() == len(solutions)


def test_three_identical_ships_symmetry():
    csp = BattleshipCSP(4, (2, 2, 2))
    labeled = BacktrackingSolver(csp, symmetry_breaking=False).count()
    assert labeled == 6 * BacktrackingSolver(csp).count() == 6 * len(brute_force(csp))


def test_limit_and_first_solution():
    csp = BattleshipCSP(6, (3, 2, 2))
    solver = BacktrackingSolver(csp)
    assert len(solver.solve_all(limit=10)) == 10
    assert solver.stats.solutions == 10
    assert csp.is_solution(BacktrackingSolver(csp).first_solution())


@pytest.mark.parametrize("seed", range(5))
def test_true_layout_always_consistent_during_real_games(seed):
    """6x6'da gerçek bir oyunun her adımında gerçek yerleşim çözümler arasında olmalı."""
    board = generate_board(CONFIG_6X6, seed=f"csp-{seed}")
    session = GameSession(make_agent("hunt_target"), board, agent_seed=seed)
    while not session.done:
        session.step()
        if session.shots % 3:
            continue
        csp = BattleshipCSP.from_observation(session.observation)
        truth = frozenset(p for p in board.placements if p not in csp.sunk_ships)
        solutions = as_unlabeled(BacktrackingSolver(csp).solutions())
        assert truth in solutions


def test_forward_checking_reduces_nodes():
    csp = BattleshipCSP(6, (3, 2, 2), misses=[(0, 0), (2, 2)], hits=[(3, 3)])
    plain = BacktrackingSolver(csp, forward_checking=False, use_mrv=False)
    smart = BacktrackingSolver(csp)
    assert plain.solve_all() and smart.solve_all()
    assert smart.stats.nodes < plain.stats.nodes
