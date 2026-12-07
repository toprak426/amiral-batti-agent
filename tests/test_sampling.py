"""Monte Carlo örnekleyici: düzgün dağılım ve 6x6'da tam sonuçla karşılaştırma (10. hafta)."""

import random
from collections import Counter

import pytest

from amiral_batti.board import Board, label_to_cell
from amiral_batti.config import CONFIG_6X6, CONFIG_10X10
from amiral_batti.csp import BacktrackingSolver, BattleshipCSP
from amiral_batti.generator import random_placements
from amiral_batti.observation import Observation
from amiral_batti.probability import cell_probabilities
from amiral_batti.sampling import ConsistentLayoutSampler, monte_carlo_map


def max_error(exact, estimate, n):
    return max(abs(exact.probability((r, c)) - estimate.probability((r, c))) for r in range(n) for c in range(n))


def test_every_sample_is_consistent():
    csp = BattleshipCSP(6, (3, 2, 2), misses=[label_to_cell("C4"), label_to_cell("D3")],
                        hits=[label_to_cell("D4")])
    sampler = ConsistentLayoutSampler(csp, seed=1)
    for sample in sampler.sample(500):
        assert csp.is_solution(sample)
    assert sampler.stats.accepted == 500 and sampler.stats.attempts >= 500


def test_uniform_without_hits():
    """3x3, gemiler [3, 2]: 36 yerleşimin her biri eşit sıklıkta örneklenmeli."""
    sampler = ConsistentLayoutSampler(BattleshipCSP(3, (3, 2)), seed=2)
    counts = Counter(frozenset(s) for s in sampler.sample(36_000))
    assert len(counts) == 36
    assert all(abs(v - 1000) < 160 for v in counts.values())     # ~5 standart sapma


def test_uniform_with_anchor_hit():
    """Çapalı örnekleme de düzgün olmalı: A1, B1 isabet, iki 2'lik gemi -> 2 yerleşim, ~%50'şer."""
    csp = BattleshipCSP(3, (2, 2), hits=[(0, 0), (0, 1)])
    counts = Counter(frozenset(s) for s in ConsistentLayoutSampler(csp, seed=3).sample(10_000))
    assert len(counts) == 2
    assert all(abs(v - 5000) < 300 for v in counts.values())


def test_uniform_with_unequal_ratios():
    """Çapayı kaplayabilen gemilerin |D^h|/|D| oranları farklıyken de düzgün olmalı (kabul/ret adımı)."""
    csp = BattleshipCSP(4, (3, 2), misses=[(0, 0)], hits=[(1, 1)])
    exact = {frozenset(s) for s in BacktrackingSolver(csp).solutions()}
    counts = Counter(frozenset(s) for s in ConsistentLayoutSampler(csp, seed=4).sample(40 * len(exact)))
    assert set(counts) == exact
    expected = 40
    assert all(abs(v - expected) < 6 * expected ** 0.5 for v in counts.values())


@pytest.mark.parametrize("seed", range(8))
def test_matches_exact_probabilities_on_6x6(seed):
    """Gerçek bir tahtadan rastgele gözlemlerde Monte Carlo tahmini tam sonuca yakın olmalı."""
    rng = random.Random(seed)
    board = Board(6, random_placements(6, CONFIG_6X6.ship_lengths, rng))
    obs = Observation.for_board(board)
    cells = [(r, c) for r in range(6) for c in range(6)]
    rng.shuffle(cells)
    for cell in cells[: rng.randint(3, 14)]:
        obs.apply(board.fire(cell))
        if board.all_sunk:
            break
    if obs.done:
        return
    csp = BattleshipCSP.from_observation(obs)
    exact = cell_probabilities(BacktrackingSolver(csp).solutions(), 6)
    estimate = ConsistentLayoutSampler(csp, seed=seed).probability_map(20_000)
    assert max_error(exact, estimate, 6) < 0.025                 # standart hata ≤ 0,0035


def test_inconsistent_observation_gives_no_samples():
    csp = BattleshipCSP(3, (2,), hits=[(0, 0), (0, 1)])         # tek gemi bu iki isabeti batmadan kaplayamaz
    sampler = ConsistentLayoutSampler(csp, seed=0)
    assert sampler.probability_map(100, max_attempts=2_000) is None


def test_reproducible_and_fast_on_10x10():
    obs = Observation(10, CONFIG_10X10.ship_lengths)
    first, stats = monte_carlo_map(obs, n_samples=500, seed="x")
    second, _ = monte_carlo_map(obs, n_samples=500, seed="x")
    assert first.counts == second.counts and first.total == 500
    assert 0.3 < stats.acceptance_rate < 0.5                    # boş 10x10'da ~%39
    assert first.expected_ship_cells() == pytest.approx(17)     # her örnekte 17 gemi hücresi
