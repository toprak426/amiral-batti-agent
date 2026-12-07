"""Monte Carlo örnekleyici: düzgün dağılım ve 6x6'da tam sonuçla karşılaştırma (10. hafta)."""

import random
from collections import Counter

import pytest

from amiral_batti.board import Board, Placement, label_to_cell
from amiral_batti.config import CONFIG_6X6, CONFIG_10X10
from amiral_batti.csp import BacktrackingSolver, BattleshipCSP
from amiral_batti.generator import generate_board, random_placements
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


def test_uniform_with_hits():
    """İsabet kapsamalı örnekleme de düzgün olmalı: A1, B1 isabet, iki 2'lik gemi -> 2 yerleşim, ~%50'şer."""
    csp = BattleshipCSP(3, (2, 2), hits=[(0, 0), (0, 1)])
    sampler = ConsistentLayoutSampler(csp, seed=3)
    counts = Counter(frozenset(s) for s in sampler.sample(10_000))
    assert len(counts) == 2
    assert all(abs(v - 5000) < 300 for v in counts.values())
    assert sampler.covered_hits == 2 and sampler.stats.acceptance_rate == 1.0


def test_uniform_with_hit_and_miss():
    """İsabeti kaplayabilen gemilerin konum sayıları farklıyken de düzgün olmalı (B(π) ağırlığı)."""
    csp = BattleshipCSP(4, (3, 2), misses=[(0, 0)], hits=[(1, 1)])
    exact = {frozenset(s) for s in BacktrackingSolver(csp).solutions()}
    counts = Counter(frozenset(s) for s in ConsistentLayoutSampler(csp, seed=4).sample(40 * len(exact)))
    assert set(counts) == exact
    expected = 40
    assert all(abs(v - expected) < 6 * expected ** 0.5 for v in counts.values())


@pytest.mark.parametrize("max_covers", [0, 1, 3, 20_000])
def test_uniform_for_every_cover_limit(max_covers):
    """Kapsama sınırı aşılıp isabetlerin bir kısmı rastlantıya bırakıldığında da dağılım düzgün kalır.

    Ölçüt ki-kare uyum istatistiğidir: 96 serbestlik derecesinde %0,1 kritik değeri ~148.
    """
    csp = BattleshipCSP(6, (4, 3, 2), misses=[(0, 0), (5, 5)], hits=[(1, 1), (2, 1), (4, 3), (3, 5)])
    expected = Counter(frozenset(s) for s in BacktrackingSolver(csp, symmetry_breaking=False).solutions())
    sampler = ConsistentLayoutSampler(csp, seed=5, max_covers=max_covers)
    samples = sampler.sample(60 * len(expected))
    assert all(csp.is_solution(s) for s in samples[:500])
    counts = Counter(frozenset(s) for s in samples)
    assert set(counts) == set(expected)
    n, total = len(samples), sum(expected.values())
    chi2 = sum((counts[k] - n * c / total) ** 2 / (n * c / total) for k, c in expected.items())
    assert chi2 < 148
    if max_covers > 100:
        assert sampler.covered_hits == 4                     # bütün isabetler kapsamayla kaplanır
    else:
        assert sampler.covered_hits < 4                      # sınır aşıldı: bir kısmı rastlantıya kaldı


def test_acceptance_does_not_collapse_with_many_hits():
    """Önceki çapalı yöntemde 5+ aktif isabetle kabul oranı ~%1'in altına düşüyordu; yenisinde düşmez.

    Durum, olasılıksal ajanın gerçek bir oyunundan (tahta ``2026:10x10:79``, 11. atıştan sonra):
    dört gemiye dağılmış 8 aktif isabet.
    """
    board = generate_board(CONFIG_10X10, seed="2026:10x10:79")
    obs = Observation.for_board(board)
    for label in "F6 E6 D6 G6 H6 F7 E7 G5 F5 E5 E8".split():
        obs.apply(board.fire(label_to_cell(label)))
    csp = BattleshipCSP.from_observation(obs)
    assert len(csp.active_hits) == 8
    sampler = ConsistentLayoutSampler(csp, seed=6)
    assert sampler.covered_hits == 8                             # bütün isabetler kapsamayla kaplanır
    samples = sampler.sample(1000)
    assert len(samples) == 1000 and all(csp.is_solution(s) for s in samples[:300])
    assert sampler.stats.acceptance_rate > 0.5


def test_scattered_hits_degrade_gracefully():
    """Beş ayrı gemiye birer isabet ve yalnızca iki ıskalama (yapay; gerçek oyunlarda görülmedi):
    kapsama sayısı sınırı aşılır, isabetlerin bir kısmı örnekten sonra denetlenir ve kabul oranı düşer.
    Örnekler yine tutarlıdır ve ajanın en az örnek sayısına (100) ulaşılır."""
    obs = Observation(10, CONFIG_10X10.ship_lengths)
    board = Board(10, [Placement.from_label(label) for label in ("B2-F2", "H3-H6", "C5-C7", "E8-G8", "J9-J10")])
    for label in ("D2", "H4", "C6", "F8", "J10", "A1", "J1"):
        obs.apply(board.fire(label_to_cell(label)))
    csp = BattleshipCSP.from_observation(obs)
    sampler = ConsistentLayoutSampler(csp, seed=6)
    assert len(csp.active_hits) == 5 and sampler.covered_hits < 5
    samples = sampler.sample(1000)
    assert len(samples) >= 100 and all(csp.is_solution(s) for s in samples)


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
