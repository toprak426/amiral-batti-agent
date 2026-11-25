"""Oyun kaydı ve tekrar oynatma."""

import json

import pytest

from amiral_batti.agents import make_agent
from amiral_batti.config import CONFIG_8X8
from amiral_batti.game import GameSession
from amiral_batti.generator import generate_board
from amiral_batti.recording import GameRecord, GameReplayer


def played_session(agent="hunt_target", seed="kayit"):
    board = generate_board(CONFIG_8X8, seed=seed)
    session = GameSession(make_agent(agent), board, agent_seed=1)
    session.run()
    return session


def test_save_load_round_trip(tmp_path):
    session = played_session()
    record = GameRecord.from_session(session, board_seed="kayit", config="8x8", note="test")
    path = record.save(tmp_path / "alt" / "oyun.json")
    loaded = GameRecord.load(path)
    assert loaded.shots == session.history
    assert loaded.ships == list(session.board.placements)
    assert loaded.agent == "hunt_target" and loaded.board_seed == "kayit"
    assert loaded.metadata == {"note": "test"}
    assert len(loaded.decision_times_ms) == loaded.num_shots
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["format"] == "amiral-batti-kayit" and data["shots"][0]["cell"][0].isalpha()


def test_replay_reproduces_every_step():
    session = played_session("random")
    replayer = GameReplayer(GameRecord.from_session(session))
    assert len(replayer) == session.shots
    assert replayer.finished
    assert replayer.observation_at(0).num_shots == 0
    final = replayer.observation_at(len(replayer))
    assert final.hits == session.observation.hits and final.done
    for step, outcome, obs in replayer.frames():
        assert obs.num_shots == step
        if outcome is not None:
            assert obs.history[-1] == outcome
    assert "[" in replayer.render(5)


def test_replay_detects_tampered_record():
    session = played_session()
    data = GameRecord.from_session(session).to_dict()
    first_miss = next(i for i, s in enumerate(data["shots"]) if s["result"] == "miss")
    data["shots"][first_miss]["result"] = "hit"
    with pytest.raises(ValueError):
        GameReplayer(GameRecord.from_dict(data))


def test_rejects_foreign_json():
    with pytest.raises(ValueError):
        GameRecord.from_dict({"format": "baska", "version": 1})


def test_replay_bounds():
    replayer = GameReplayer(GameRecord.from_session(played_session()))
    with pytest.raises(IndexError):
        replayer.observation_at(len(replayer) + 1)
