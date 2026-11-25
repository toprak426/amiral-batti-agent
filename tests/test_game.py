"""Ortak ajan yapısı ve oyun döngüsü."""

import pytest

from amiral_batti.agents import Agent, make_agent
from amiral_batti.board import Board, InvalidShotError, Placement, ShotResult
from amiral_batti.config import CONFIGS
from amiral_batti.game import GameOverError, GameSession, play_game
from amiral_batti.generator import generate_board
from amiral_batti.observation import CellState, Observation


class FixedAgent(Agent):
    """Hücreleri sırayla (A1, B1, ...) deneyen deterministik test ajanı."""

    name = "fixed"

    def select_shot(self, observation):
        return observation.unshot_cells()[0]


class RepeatingAgent(Agent):
    name = "repeating"

    def select_shot(self, observation):
        return (0, 0)


class OutsideAgent(Agent):
    name = "outside"

    def select_shot(self, observation):
        return (99, 99)


def small_board():
    return Board(4, [Placement(0, 0, 2, True), Placement(2, 3, 2, False)])


def test_game_loop_counts_and_observation():
    board = small_board()
    result = play_game(FixedAgent(), board)
    assert board.all_sunk
    assert result.shots == len(result.history) == len(result.decision_times_ms)
    assert result.hits == 4
    # Sabit ajan satır satır gider: son gemi hücresi D4 (indeks 15).
    assert result.shots == 16
    assert result.history[1].result is ShotResult.SUNK


def test_session_step_by_step():
    session = GameSession(FixedAgent(), small_board())
    first = session.step()
    assert first.cell == (0, 0) and first.result is ShotResult.HIT
    obs = session.observation
    assert obs.state_of((0, 0)) is CellState.HIT
    second = session.step()
    assert second.result is ShotResult.SUNK
    assert obs.state_of((0, 0)) is CellState.SUNK
    assert obs.remaining_ship_lengths == (2,)
    assert obs.active_hits == set()
    session.run()
    with pytest.raises(GameOverError):
        session.step()


def test_invalid_agent_moves_are_rejected():
    with pytest.raises(InvalidShotError):
        GameSession(RepeatingAgent(), small_board()).run()
    with pytest.raises(InvalidShotError):
        GameSession(OutsideAgent(), small_board()).run()


def test_session_requires_fresh_board():
    board = small_board()
    board.fire((3, 0))
    with pytest.raises(ValueError):
        GameSession(FixedAgent(), board)


@pytest.mark.parametrize("name", list(CONFIGS))
def test_every_game_ends_within_board_cells(name):
    config = CONFIGS[name]
    for seed in range(20):
        board = generate_board(config, seed=seed)
        result = play_game(make_agent("random"), board, agent_seed=seed)
        assert config.total_ship_cells <= result.shots <= config.num_cells
        assert result.hits == config.total_ship_cells


def test_observation_tracks_remaining_ships():
    obs = Observation(6, (3, 2, 2))
    assert obs.remaining_ship_lengths == (3, 2, 2)
    from amiral_batti.board import ShotOutcome
    obs.apply(ShotOutcome((0, 0), ShotResult.HIT))
    obs.apply(ShotOutcome((0, 1), ShotResult.SUNK, Placement(0, 0, 2, True)))
    assert obs.remaining_ship_lengths == (3, 2)
    assert obs.sunk_cells == {(0, 0), (0, 1)}
    with pytest.raises(InvalidShotError):
        obs.apply(ShotOutcome((0, 0), ShotResult.MISS))
    assert obs.copy().history == obs.history
