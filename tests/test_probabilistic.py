"""Olasılıksal ajan (CSP + hücre olasılığı)."""

import statistics

import pytest

from amiral_batti.agents import ProbabilisticAgent, make_agent
from amiral_batti.agents.probabilistic import APPROX, EXACT, MONTE_CARLO
from amiral_batti.board import Board, Placement, ShotOutcome, ShotResult, neighbors
from amiral_batti.config import CONFIGS
from amiral_batti.game import GameSession, play_game
from amiral_batti.generator import generate_boards
from amiral_batti.observation import Observation
from amiral_batti.probability import probability_map


def test_registered():
    agent = make_agent("probabilistic")
    assert isinstance(agent, ProbabilisticAgent)
    assert agent.name == "probabilistic"


def test_plays_6x6_games_without_errors():
    config = CONFIGS["6x6"]
    agent = ProbabilisticAgent()
    for seed, board in generate_boards(config, 30):
        result = play_game(agent, board, agent_seed=seed)
        cells = [o.cell for o in result.history]
        assert len(cells) == len(set(cells))
        assert result.hits == config.total_ship_cells
        assert agent.method_counts[APPROX] == 0          # 6x6'da her tur tam sayım


@pytest.mark.parametrize("config_name", ["8x8", "10x10"])
def test_plays_large_boards_with_monte_carlo(config_name):
    """Büyük tahtada oyunun başında Monte Carlo örneklemeyle oynar, sonra tam sayıma geçer (10. hafta)."""
    config = CONFIGS[config_name]
    agent = ProbabilisticAgent(n_samples=300)
    seed, board = generate_boards(config, 1)[0]
    result = play_game(agent, board, agent_seed=seed)
    assert result.hits == config.total_ship_cells
    assert len({o.cell for o in result.history}) == result.shots
    assert agent.method_counts[MONTE_CARLO] > 0
    assert agent.method_counts[EXACT] > 0                # oyun ilerleyince tam sayıma geçer


def test_large_board_fallback_without_monte_carlo():
    """Monte Carlo kapatılırsa eski geçici yöntem (bağımsız gemi yoğunluğu) kullanılır."""
    config = CONFIGS["8x8"]
    agent = ProbabilisticAgent(use_monte_carlo=False, max_solutions=20_000)
    seed, board = generate_boards(config, 1)[0]
    result = play_game(agent, board, agent_seed=seed)
    assert result.hits == config.total_ship_cells
    assert agent.method_counts[APPROX] > 0 and agent.method_counts[MONTE_CARLO] == 0


def test_every_shot_is_a_most_likely_cell():
    """Her atış, o anki kesin olasılık haritasında en olası hücrelerden biri olmalı."""
    seed, board = generate_boards(CONFIGS["6x6"], 1, base_seed=7)[0]
    session = GameSession(ProbabilisticAgent(), board, agent_seed=seed)
    while not session.done:
        obs = session.observation.copy()
        best = probability_map(obs).most_likely_cells(exclude=obs.shot_cells)
        outcome = session.step()
        assert outcome.cell in best


def test_first_shot_uses_cached_empty_board_map():
    obs = Observation(6, (3, 2, 2))
    first, second = ProbabilisticAgent(), ProbabilisticAgent()
    method, pmap = first.compute_map(obs)
    assert method == EXACT and pmap.total == 56_824
    assert second.compute_map(obs)[1] is pmap            # önbellekten aynı nesne
    # Boş 6x6 tahtada en olası hücreler ortadaki dört hücredir.
    assert set(pmap.most_likely_cells()) == {(2, 2), (2, 3), (3, 2), (3, 3)}


def test_targets_neighbors_after_hit():
    """Hunt/target ayrıca programlanmadığı hâlde isabetten sonra komşuya ateş eder."""
    obs = Observation(6, (3, 2, 2))
    obs.apply(ShotOutcome((3, 3), ShotResult.HIT))
    agent = ProbabilisticAgent(seed=0)
    agent.reset(obs)
    assert agent.select_shot(obs) in neighbors((3, 3), 6)


def test_proposal_example():
    """Öneri örneği: D4 isabet, C4 ve D3 ıskalama -> E4 ve D5 eşit en olası; F4 de ıskalanınca D5."""
    obs = Observation(6, (3, 2, 2))
    for cell, result in [((3, 3), ShotResult.HIT), ((3, 2), ShotResult.MISS), ((2, 3), ShotResult.MISS)]:
        obs.apply(ShotOutcome(cell, result))
    agent = ProbabilisticAgent(seed=0)
    agent.reset(obs)
    assert agent.select_shot(obs) in {(3, 4), (4, 3)}
    obs.apply(ShotOutcome((3, 5), ShotResult.MISS))
    assert agent.select_shot(obs) == (4, 3)


def test_approx_map_prefers_cells_next_to_hits():
    obs = Observation(8, (4, 3, 3, 2))
    obs.apply(ShotOutcome((4, 4), ShotResult.HIT))
    agent = ProbabilisticAgent(seed=0, max_search_space=0, use_monte_carlo=False)   # yalnızca yaklaşık
    agent.reset(obs)
    assert agent.select_shot(obs) in neighbors((4, 4), 8)
    assert agent.last_method == APPROX


def test_sunk_ship_is_not_targeted_again():
    board = Board(6, [Placement(0, 0, 2, True), Placement(5, 4, 2, True), Placement(2, 2, 3, False)])
    session = GameSession(ProbabilisticAgent(), board, agent_seed=1)
    session.run()
    shots = [o.cell for o in session.history]
    assert len(shots) == len(set(shots))


def test_same_seed_same_game():
    seed, board = generate_boards(CONFIGS["6x6"], 1)[0]
    first = play_game(ProbabilisticAgent(), board.copy(), agent_seed="x")
    second = play_game(ProbabilisticAgent(), board.copy(), agent_seed="x")
    assert first.history == second.history


def test_beats_strongest_baseline_on_6x6():
    """100 oyunda (aynı tahtalar) en güçlü baseline'dan daha az atış."""
    boards = generate_boards(CONFIGS["6x6"], 100)
    probabilistic = [play_game(make_agent("probabilistic"), b.copy(), agent_seed=s).shots for s, b in boards]
    baseline = [play_game(make_agent("hunt_target_plus"), b.copy(), agent_seed=s).shots for s, b in boards]
    assert statistics.fmean(probabilistic) < statistics.fmean(baseline)
