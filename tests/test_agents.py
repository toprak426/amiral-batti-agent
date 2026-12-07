"""Rastgele ve hunt-target ajanları."""

import pytest

from amiral_batti.agents import AGENT_FACTORIES, BASELINE_AGENTS, HuntTargetAgent, RandomAgent, make_agent
from amiral_batti.board import Board, Placement, ShotOutcome, ShotResult, neighbors
from amiral_batti.config import CONFIGS
from amiral_batti.game import GameSession, play_game
from amiral_batti.generator import generate_boards
from amiral_batti.observation import Observation


def test_registry():
    assert set(BASELINE_AGENTS) | {"probabilistic", "oracle", "datagenetics"} == set(AGENT_FACTORIES)
    for name in AGENT_FACTORIES:
        assert make_agent(name).name == name
    with pytest.raises(ValueError):
        make_agent("yok")


@pytest.mark.parametrize("name", BASELINE_AGENTS)
@pytest.mark.parametrize("config_name", list(CONFIGS))
def test_agents_play_hundreds_of_games(name, config_name):
    """Her baseline her tahtada yüzlerce oyunu hatasız bitirmeli (aynı hücreye iki kez ateş yok).

    Olasılıksal ajan daha yavaş olduğundan daha az oyunla ``test_probabilistic.py``'de sınanır.
    """
    config = CONFIGS[config_name]
    agent = make_agent(name)
    for seed, board in generate_boards(config, 200):
        result = play_game(agent, board, agent_seed=seed)
        cells = [o.cell for o in result.history]
        assert len(cells) == len(set(cells))
        assert result.hits == config.total_ship_cells
        assert result.shots <= config.num_cells


@pytest.mark.parametrize("name", BASELINE_AGENTS)
def test_same_seed_same_game(name):
    seed, board = generate_boards(CONFIGS["8x8"], 1)[0]
    first = play_game(make_agent(name), board.copy(), agent_seed="x")
    second = play_game(make_agent(name), board.copy(), agent_seed="x")
    assert first.history == second.history


def test_random_agent_is_uniform_on_first_shot():
    obs = Observation(3, (2,))
    counts = {}
    agent = RandomAgent()
    for seed in range(9000):
        agent.reset(obs, seed=seed)
        cell = agent.select_shot(obs)
        counts[cell] = counts.get(cell, 0) + 1
    assert len(counts) == 9
    assert all(abs(v - 1000) < 150 for v in counts.values())


def test_hunt_target_shoots_neighbors_after_hit():
    board = Board(6, [Placement(2, 2, 3, True)])  # C3-E3
    agent = HuntTargetAgent(seed=0)
    session = GameSession(agent, board)
    obs = session.observation
    # İlk isabete kadar oyna.
    while not obs.hits:
        session.step()
    hit = next(iter(obs.hits))
    following = session.step()
    assert following.cell in neighbors(hit, 6)
    assert agent.mode in ("target", "hunt")


def test_hunt_target_follows_the_ship():
    board = Board(6, [Placement(2, 2, 3, True)])
    agent = HuntTargetAgent(seed=0)
    session = GameSession(agent, board)
    obs = session.observation
    while not obs.hits:
        session.step()
    shots_at_first_hit = session.shots
    session.run()
    # Bir gemiyi bulduktan sonra en fazla (2 * 4) ek atışla batırmalı.
    assert session.shots - shots_at_first_hit <= 8


def test_parity_hunts_even_cells_first():
    board = Board(6, [Placement(5, 4, 2, True)])  # E6-F6
    agent = HuntTargetAgent(seed=3, parity=True)
    session = GameSession(agent, board)
    while not session.observation.hits:
        outcome = session.step()
        assert (outcome.cell[0] + outcome.cell[1]) % 2 == 0


def feed(agent, obs, outcomes):
    for outcome in outcomes:
        obs.apply(outcome)
        agent.update(outcome, obs)


SINK_B2_C2 = [ShotOutcome((1, 1), ShotResult.HIT),
              ShotOutcome((1, 2), ShotResult.SUNK, Placement(1, 1, 2, True))]


def test_classic_keeps_shooting_around_sunk_ship():
    obs = Observation(6, (2, 2))
    agent = make_agent("hunt_target")
    agent.reset(obs)
    feed(agent, obs, SINK_B2_C2)
    assert agent.mode == "target"   # klasik sürüm batan geminin komşularını hâlâ dener


def test_plus_variant_drops_targets_around_sunk_ship():
    obs = Observation(6, (2, 2))
    agent = make_agent("hunt_target_plus")
    agent.reset(obs)
    feed(agent, obs, SINK_B2_C2)
    assert agent.mode == "hunt"     # gemi battı, başka aktif isabet yok


def test_plus_variant_keeps_targets_of_other_ship():
    # B2 (A gemisi) ve B3 (B gemisi) isabet; A gemisi (B2-C2) batıyor. B3'ün komşuları kalmalı.
    obs = Observation(6, (2, 2))
    agent = make_agent("hunt_target_plus")
    agent.reset(obs)
    feed(agent, obs, [ShotOutcome((1, 1), ShotResult.HIT), ShotOutcome((2, 1), ShotResult.HIT),
                      ShotOutcome((1, 2), ShotResult.SUNK, Placement(1, 1, 2, True))])
    remaining = set()
    while agent.mode == "target":
        cell = agent.select_shot(obs)
        remaining.add(cell)
        obs.apply(ShotOutcome(cell, ShotResult.MISS))
    assert remaining == {(3, 1), (2, 0), (2, 2)}


@pytest.mark.parametrize("config_name", list(CONFIGS))
def test_datagenetics_agent_plays_with_independent_density(config_name):
    """Karşılaştırma ajanı (DataGenetics yoğunluğu) oyunları hatasız bitirir ve her kararı yaklaşık
    yöntemle (gemiler ayrı sayılarak) verir."""
    config = CONFIGS[config_name]
    agent = make_agent("datagenetics")
    for seed, board in generate_boards(config, 30):
        result = play_game(agent, board, agent_seed=seed)
        cells = [o.cell for o in result.history]
        assert len(cells) == len(set(cells)) and result.hits == config.total_ship_cells
        assert agent.method_counts["approx"] == result.shots
        assert agent.method_counts["exact"] == agent.method_counts["monte_carlo"] == 0
