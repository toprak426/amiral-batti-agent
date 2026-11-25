"""Oyun kaydı ve tekrar oynatma.

Bir oyun, okunabilir bir JSON dosyasına kaydedilir::

    {
      "format": "amiral-batti-kayit",
      "version": 1,
      "board_size": 6,
      "ship_lengths": [3, 2, 2],
      "ships": [{"start": "B2", "length": 3, "orientation": "H"}, ...],
      "agent": "hunt_target",
      "agent_seed": "2026:6x6:0:hunt_target",
      "board_seed": "2026:6x6:0",
      "shots": [{"cell": "D4", "result": "hit", "sunk": null, "time_ms": 0.01}, ...],
      ...
    }

``GameReplayer`` kaydı tekrar oynatır: gerçek gemi yerleşimiyle yeni bir tahta
kurar, atışları sırayla uygular ve her sonucun kayıttakiyle aynı olduğunu
doğrular (bozuk ya da elle değiştirilmiş kayıtlar yakalanır). İstenen herhangi
bir adımdaki gözlem (``observation_at``) Streamlit arayüzünde ve CLI'da gösterilir.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from .board import Board, Placement, ShotOutcome
from .game import GameSession
from .observation import Observation
from .render import render_observation

FORMAT_NAME = "amiral-batti-kayit"
FORMAT_VERSION = 1


@dataclass
class GameRecord:
    board_size: int
    ship_lengths: list[int]
    ships: list[Placement]
    agent: str
    shots: list[ShotOutcome]
    decision_times_ms: list[float] = field(default_factory=list)
    agent_seed: int | str | None = None
    board_seed: int | str | None = None
    config: str | None = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    metadata: dict = field(default_factory=dict)

    @property
    def num_shots(self) -> int:
        return len(self.shots)

    @classmethod
    def from_session(cls, session: GameSession, board_seed=None, config: str | None = None,
                     **metadata) -> "GameRecord":
        return cls(
            board_size=session.board.size,
            ship_lengths=list(session.board.ship_lengths),
            ships=list(session.board.placements),
            agent=session.agent.name,
            shots=list(session.history),
            decision_times_ms=list(session.decision_times_ms),
            agent_seed=session.agent_seed,
            board_seed=board_seed,
            config=config,
            metadata=metadata,
        )

    # -- JSON
    def to_dict(self) -> dict:
        shots = []
        for i, outcome in enumerate(self.shots):
            entry = outcome.to_dict()
            if i < len(self.decision_times_ms):
                entry["time_ms"] = round(self.decision_times_ms[i], 4)
            shots.append(entry)
        return {
            "format": FORMAT_NAME,
            "version": FORMAT_VERSION,
            "created_at": self.created_at,
            "config": self.config,
            "board_size": self.board_size,
            "ship_lengths": self.ship_lengths,
            "ships": [p.to_dict() for p in self.ships],
            "agent": self.agent,
            "agent_seed": self.agent_seed,
            "board_seed": self.board_seed,
            "num_shots": self.num_shots,
            "shots": shots,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "GameRecord":
        if data.get("format") != FORMAT_NAME:
            raise ValueError("Bu dosya bir Amiral Battı oyun kaydı değil.")
        if data.get("version") != FORMAT_VERSION:
            raise ValueError(f"Desteklenmeyen kayıt sürümü: {data.get('version')}")
        shots = data["shots"]
        return cls(
            board_size=int(data["board_size"]),
            ship_lengths=[int(x) for x in data["ship_lengths"]],
            ships=[Placement.from_dict(p) for p in data["ships"]],
            agent=data["agent"],
            shots=[ShotOutcome.from_dict(s) for s in shots],
            decision_times_ms=[float(s["time_ms"]) for s in shots if "time_ms" in s],
            agent_seed=data.get("agent_seed"),
            board_seed=data.get("board_seed"),
            config=data.get("config"),
            created_at=data.get("created_at", ""),
            metadata=data.get("metadata") or {},
        )

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)

    @classmethod
    def from_json(cls, text: str) -> "GameRecord":
        return cls.from_dict(json.loads(text))

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_json(), encoding="utf-8")
        return path

    @classmethod
    def load(cls, path: str | Path) -> "GameRecord":
        return cls.from_json(Path(path).read_text(encoding="utf-8"))


class GameReplayer:
    """Bir kaydı adım adım tekrar oynatır ve tutarlılığını doğrular."""

    def __init__(self, record: GameRecord):
        self.record = record
        self.board = Board(record.board_size, record.ships)
        if sorted(self.board.ship_lengths) != sorted(record.ship_lengths):
            raise ValueError("Kayıttaki gemi uzunlukları ile gemi yerleşimleri uyuşmuyor.")
        self._observations = [Observation.for_board(self.board)]
        replay_board = self.board.copy()
        obs = Observation.for_board(self.board)
        for step, recorded in enumerate(record.shots, start=1):
            actual = replay_board.fire(recorded.cell)
            if actual != recorded:
                raise ValueError(
                    f"Kayıt tutarsız: {step}. atışta kayıt '{recorded.describe()}' diyor, "
                    f"tahta '{actual.describe()}' veriyor.")
            obs.apply(actual)
            self._observations.append(obs.copy())
        self.finished = replay_board.all_sunk

    def __len__(self) -> int:
        return len(self.record.shots)

    def observation_at(self, step: int) -> Observation:
        """``step`` atış yapıldıktan sonraki gözlem (0 = oyun başı)."""
        if not 0 <= step <= len(self):
            raise IndexError(f"Adım 0 ile {len(self)} arasında olmalıdır.")
        return self._observations[step]

    def outcome_at(self, step: int) -> ShotOutcome | None:
        return self.record.shots[step - 1] if step >= 1 else None

    def frames(self) -> Iterator[tuple[int, ShotOutcome | None, Observation]]:
        for step in range(len(self) + 1):
            yield step, self.outcome_at(step), self.observation_at(step)

    def render(self, step: int, show_ships: bool = True) -> str:
        outcome = self.outcome_at(step)
        return render_observation(self.observation_at(step), self.board if show_ships else None,
                                  last=outcome.cell if outcome else None)
