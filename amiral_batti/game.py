"""Oyun döngüsü: ajan seçer -> ortam ateş eder -> gözlem güncellenir -> ajana bildirilir.

İki kullanım biçimi vardır:

* ``play_game(agent, board)`` oyunu sonuna kadar oynatır (deneyler için).
* ``GameSession`` oyunu adım adım oynatır (Streamlit demosu ve kayıt için).
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from .agents.base import Agent
from .board import Board, Cell, InvalidShotError, ShotOutcome, ShotResult, cell_to_label, in_bounds
from .observation import Observation


class GameOverError(RuntimeError):
    """Bitmiş bir oyunda yeni atış istendi."""


@dataclass
class GameResult:
    agent_name: str
    board_size: int
    shots: int
    decision_times_ms: list[float] = field(repr=False)
    history: list[ShotOutcome] = field(repr=False)

    @property
    def hits(self) -> int:
        return sum(1 for o in self.history if o.result is not ShotResult.MISS)

    @property
    def total_time_ms(self) -> float:
        return sum(self.decision_times_ms)

    @property
    def mean_time_ms(self) -> float:
        return self.total_time_ms / len(self.decision_times_ms) if self.decision_times_ms else 0.0

    @property
    def max_time_ms(self) -> float:
        return max(self.decision_times_ms, default=0.0)


class GameSession:
    """Bir ajanın bir tahtada oynadığı tek oyun."""

    def __init__(self, agent: Agent, board: Board, agent_seed: int | str | None = None,
                 max_shots: int | None = None):
        if board.shots_fired:
            raise ValueError("Oyun, hiç atış yapılmamış bir tahtayla başlamalıdır (board.copy()).")
        self.agent = agent
        self.board = board
        self.agent_seed = agent_seed
        self.observation = Observation.for_board(board)
        self.max_shots = max_shots if max_shots is not None else board.size * board.size
        self.decision_times_ms: list[float] = []
        agent.reset(self.observation, seed=agent_seed)

    @property
    def done(self) -> bool:
        return self.board.all_sunk

    @property
    def history(self) -> list[ShotOutcome]:
        return self.observation.history

    @property
    def shots(self) -> int:
        return self.observation.num_shots

    def _validate(self, cell) -> Cell:
        try:
            row, col = cell
            cell = (int(row), int(col))
        except (TypeError, ValueError):
            raise InvalidShotError(f"{self.agent.name} geçersiz bir değer döndürdü: {cell!r}") from None
        if not in_bounds(cell, self.board.size):
            raise InvalidShotError(f"{self.agent.name} tahta dışına ateş etmek istedi: {cell}")
        if self.observation.is_shot(cell):
            raise InvalidShotError(
                f"{self.agent.name} aynı hücreye ikinci kez ateş etmek istedi: {cell_to_label(cell)}")
        return cell

    def step(self) -> ShotOutcome:
        """Tek bir tur oynatır ve atış sonucunu döndürür."""
        if self.done:
            raise GameOverError("Bütün gemiler battı; oyun bitti.")
        if self.shots >= self.max_shots:
            raise GameOverError(f"Atış sınırına ({self.max_shots}) ulaşıldı.")
        start = time.perf_counter()
        cell = self.agent.select_shot(self.observation)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        cell = self._validate(cell)
        outcome = self.board.fire(cell)
        self.observation.apply(outcome)
        if outcome.result is ShotResult.HIT and getattr(self.agent, "uses_oracle", False):
            # Yalnızca üst sınır (oracle) ajanı: isabet alan geminin yeri açıklanır.
            self.agent.reveal(self.board.ship_at(cell))
        self.agent.update(outcome, self.observation)
        self.decision_times_ms.append(elapsed_ms)
        return outcome

    def run(self) -> GameResult:
        """Oyunu sonuna kadar oynatır."""
        while not self.done:
            self.step()
        return self.result()

    def result(self) -> GameResult:
        return GameResult(
            agent_name=self.agent.name,
            board_size=self.board.size,
            shots=self.shots,
            decision_times_ms=list(self.decision_times_ms),
            history=list(self.history),
        )


def play_game(agent: Agent, board: Board, agent_seed: int | str | None = None,
              max_shots: int | None = None) -> GameResult:
    """``agent`` ajanını ``board`` tahtasında oyun bitene kadar oynatır."""
    return GameSession(agent, board, agent_seed=agent_seed, max_shots=max_shots).run()
