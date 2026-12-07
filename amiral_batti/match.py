"""İkili karşılaştırma (maç) modu: iki ajan ayrı tahtalarda aynı anda oynar.

Sorumlu: **Recep Eray Genç** (10. hafta).

Gerçek oyundaki gibi iki oyuncu sırayla birer atış yapar: A, B'nin gemilerinin bulunduğu tahtaya;
B, A'nınkine ateş eder. Bütün gemileri önce batıran kazanır. Sırayla oynandığı için beraberlik
yoktur; ama ilk başlayan avantajlıdır. Bu yüzden her eşleşme **rövanşla** iki kez oynanır:
ikinci maçta tahtalar ve başlama sırası yer değiştirir. Böylece hem tahta şansı hem ilk hamle
avantajı dengelenir.

Ajanlar birbirinin hamlesini görmez ve birbirini etkilemez. Bu yüzden A başladığında A'nın
kazanması ``atış_A <= atış_B`` ile aynıdır, B başladığında ``atış_A < atış_B``.

* ``Match`` / ``play_match``: maçı adım adım oynatır (demo arayüzü, ``python -m amiral_batti match``).
* ``match_win_rates``: aynı kuralı deney sonuçlarındaki atış sayılarına uygular; binlerce maçın
  kazanma oranını yeniden oynatmadan hesaplar. İkisinin aynı sonucu verdiği testlerde doğrulanır.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Sequence

from .agents.base import Agent
from .board import Board, ShotOutcome
from .game import GameSession


@dataclass
class MatchResult:
    """Maç sonucu. Kaybedenin atış sayısı, maç bittiği andaki (yarıda kalan) sayıdır."""

    agent_a: str
    agent_b: str
    first: str            # "A" ya da "B"
    winner: str           # "A" ya da "B"
    shots_a: int
    shots_b: int
    log: list[tuple[str, ShotOutcome]] = field(default_factory=list, repr=False)

    @property
    def winner_name(self) -> str:
        return self.agent_a if self.winner == "A" else self.agent_b


class Match:
    """Adım adım oynatılabilen bir maç.

    ``board_for_a``: A'nın ateş ettiği tahta (B'nin gemileri); ``board_for_b``: B'nin ateş ettiği tahta.
    """

    def __init__(self, agent_a: Agent, agent_b: Agent, board_for_a: Board, board_for_b: Board,
                 first: str = "A", seed_a: int | str | None = None, seed_b: int | str | None = None):
        if first not in ("A", "B"):
            raise ValueError("first 'A' ya da 'B' olmalıdır.")
        self.sessions = {
            "A": GameSession(agent_a, board_for_a, agent_seed=seed_a),
            "B": GameSession(agent_b, board_for_b, agent_seed=seed_b),
        }
        self.first = first
        self.turn = first
        self.winner: str | None = None
        self.log: list[tuple[str, ShotOutcome]] = []

    @property
    def done(self) -> bool:
        return self.winner is not None

    def step(self) -> tuple[str, ShotOutcome]:
        """Sırası gelen oyuncunun bir atışını oynatır."""
        if self.done:
            raise RuntimeError("Maç bitti.")
        player = self.turn
        session = self.sessions[player]
        outcome = session.step()
        self.log.append((player, outcome))
        if session.done:
            self.winner = player
        else:
            self.turn = "B" if player == "A" else "A"
        return player, outcome

    def run(self) -> MatchResult:
        while not self.done:
            self.step()
        return self.result()

    def result(self) -> MatchResult:
        if not self.done:
            raise RuntimeError("Maç henüz bitmedi.")
        return MatchResult(self.sessions["A"].agent.name, self.sessions["B"].agent.name, self.first,
                           self.winner, self.sessions["A"].shots, self.sessions["B"].shots, list(self.log))


def play_match(agent_a: Agent, agent_b: Agent, board_for_a: Board, board_for_b: Board, first: str = "A",
               seed_a: int | str | None = None, seed_b: int | str | None = None) -> MatchResult:
    return Match(agent_a, agent_b, board_for_a, board_for_b, first, seed_a, seed_b).run()


def winner_from_shots(shots_a: int, shots_b: int, first: str) -> str:
    """Sırayla oynanan maçta kazanan (ajanlar birbirini etkilemediği için atış sayısı yeter)."""
    if first == "A":
        return "A" if shots_a <= shots_b else "B"
    return "B" if shots_b <= shots_a else "A"


def match_win_rates(shots_a: Sequence[int], shots_b: Sequence[int]) -> dict[str, float]:
    """Aynı tahta listesinde oynanmış iki ajanın rövanşlı maç sonuçları.

    ``shots_x[i]``: ajanın ``i``. tahtadaki atış sayısı. ``k``. eşleşme ``2k`` ve ``2k+1``
    tahtalarını kullanır: 1. maçta A ``2k``'ya, B ``2k+1``'e ateş eder ve A başlar; rövanşta
    tahtalar ve başlama sırası değişir.
    """
    if len(shots_a) != len(shots_b):
        raise ValueError("İki ajanın oyun sayısı eşit olmalıdır.")
    a_wins = matches = first_wins = 0
    for k in range(len(shots_a) // 2):
        x, y = 2 * k, 2 * k + 1
        for a_board, b_board, first in ((x, y, "A"), (y, x, "B")):
            winner = winner_from_shots(shots_a[a_board], shots_b[b_board], first)
            matches += 1
            a_wins += winner == "A"
            first_wins += winner == first
    if matches == 0:
        raise ValueError("En az iki tahta gereklidir.")
    return {"matches": matches, "a_wins": a_wins, "b_wins": matches - a_wins,
            "a_win_rate": a_wins / matches, "first_player_win_rate": first_wins / matches}


def win_rate_matrix(shots_by_agent: dict[str, Sequence[int]], agents: Iterable[str]) -> dict[tuple[str, str], float]:
    """Bütün ajan çiftleri için satırdaki ajanın sütundaki ajana karşı maç kazanma oranı."""
    agents = list(agents)
    matrix = {}
    for a in agents:
        for b in agents:
            if a != b:
                matrix[(a, b)] = match_win_rates(shots_by_agent[a], shots_by_agent[b])["a_win_rate"]
    return matrix


__all__ = ["Match", "MatchResult", "play_match", "winner_from_shots", "match_win_rates", "win_rate_matrix"]
