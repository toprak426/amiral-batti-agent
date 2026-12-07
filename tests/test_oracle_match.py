"""Oracle (üst sınır) ajanı, ikili maç modu ve paralel deney."""

import statistics

import pytest

from amiral_batti.agents import OracleAgent, make_agent
from amiral_batti.board import ShotResult
from amiral_batti.config import CONFIGS
from amiral_batti.experiment import run_experiment, run_experiment_parallel, shots_by
from amiral_batti.game import GameSession
from amiral_batti.generator import generate_board, generate_boards
from amiral_batti.match import Match, match_win_rates, play_match, win_rate_matrix, winner_from_shots


# ------------------------------------------------------------------ oracle
def test_oracle_never_misses_after_first_hit():
    """İlk isabetten sonra gemi bitene kadar her atış isabet olmalı."""
    for seed, board in generate_boards(CONFIGS["8x8"], 4):
        session = GameSession(OracleAgent(n_samples=200), board, agent_seed=seed)
        session.run()
        remaining = 0
        for outcome in session.history:
            if remaining:
                assert outcome.result is not ShotResult.MISS
                remaining -= 1
            elif outcome.result is ShotResult.HIT:
                remaining = board.ship_at(outcome.cell).length - 1
        misses = sum(o.result is ShotResult.MISS for o in session.history)
        assert session.shots == misses + CONFIGS["8x8"].total_ship_cells


def test_oracle_is_upper_bound_on_6x6():
    rows = run_experiment(CONFIGS["6x6"], ["probabilistic", "oracle"], n_games=60)
    oracle = statistics.fmean(shots_by(rows, "6x6", "oracle"))
    main = statistics.fmean(shots_by(rows, "6x6", "probabilistic"))
    assert oracle < main


def test_only_oracle_gets_revealed_ships():
    board = generate_board(CONFIGS["6x6"], seed=1)
    agent = make_agent("probabilistic")
    assert not getattr(agent, "uses_oracle", False)
    GameSession(agent, board, agent_seed=1).run()        # reveal çağrılmaz; çağrılsaydı AttributeError


# ------------------------------------------------------------------ maç modu
def test_match_alternates_and_first_player_wins_ties():
    assert winner_from_shots(30, 30, "A") == "A"
    assert winner_from_shots(30, 30, "B") == "B"
    assert winner_from_shots(29, 30, "B") == "A"
    a, b = generate_board(CONFIGS["6x6"], seed="a"), generate_board(CONFIGS["6x6"], seed="b")
    match = Match(make_agent("hunt_target"), make_agent("random"), a, b, first="A", seed_a=1, seed_b=2)
    players = []
    while not match.done:
        players.append(match.step()[0])
    assert players[:4] == ["A", "B", "A", "B"]
    result = match.result()
    # Maç bitince kaybeden yarıda kalır: A başladığı için B, A'dan ya bir eksik ya eşit atış yapmıştır.
    if result.winner == "A":
        assert result.shots_b == result.shots_a - 1
    else:
        assert result.shots_a == result.shots_b
    assert len(result.log) == result.shots_a + result.shots_b


@pytest.mark.parametrize("first", ["A", "B"])
def test_played_match_agrees_with_shot_rule(first):
    """Adım adım oynanan maçın kazananı, ayrı oyunların atış sayılarından hesaplananla aynı olmalı."""
    for k in range(6):
        a_board = generate_board(CONFIGS["8x8"], seed=f"m{k}a")
        b_board = generate_board(CONFIGS["8x8"], seed=f"m{k}b")
        result = play_match(make_agent("hunt_target_plus"), make_agent("hunt_target"),
                            a_board.copy(), b_board.copy(), first=first, seed_a=k, seed_b=k)
        alone_a = GameSession(make_agent("hunt_target_plus"), a_board.copy(), agent_seed=k).run().shots
        alone_b = GameSession(make_agent("hunt_target"), b_board.copy(), agent_seed=k).run().shots
        assert result.winner == winner_from_shots(alone_a, alone_b, first)


def test_match_win_rates_with_rematch():
    stats = match_win_rates([10, 20, 15, 15], [20, 10, 15, 15])
    assert stats["matches"] == 4
    # eşleşme 0: A 10 vs B 10 (A başlar -> A), rövanş A 20 vs B 20 (B başlar -> B)
    # eşleşme 1: A 15 vs B 15 (A başlar -> A), rövanş A 15 vs B 15 (B başlar -> B)
    assert stats["a_wins"] == 2 and stats["first_player_win_rate"] == 1.0
    matrix = win_rate_matrix({"x": [10] * 4, "y": [20] * 4}, ["x", "y"])
    assert matrix[("x", "y")] == 1.0 and matrix[("y", "x")] == 0.0


# ------------------------------------------------------------------ paralel deney
def test_parallel_experiment_matches_sequential():
    agents = ["hunt_target_plus", ("N=50", "probabilistic", {"n_samples": 50})]
    seq = run_experiment(CONFIGS["8x8"], agents, n_games=6)
    par = run_experiment_parallel(CONFIGS["8x8"], agents, n_games=6, workers=2, chunk_size=2)
    assert [(r.game, r.agent, r.shots) for r in seq] == [(r.game, r.agent, r.shots) for r in par]
