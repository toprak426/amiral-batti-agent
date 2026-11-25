"""Hunt-target ajanı (ikinci baseline).

DataGenetics (Berry, 2011) analizindeki klasik strateji:

* **Hunt (avlanma) modu:** İsabet alana kadar rastgele ateş eder.
* **Target (hedef) modu:** İsabet alınca o hücrenin henüz ateş edilmemiş dört
  komşusunu (üst, alt, sol, sağ) bir yığına (stack) ekler ve yığından çekerek
  ateş eder. Yeni her isabette o hücrenin komşuları da yığına eklenir.
  Yığın boşalınca hunt moduna döner.

Seçenekler:

* ``parity=True`` — DataGenetics'teki "dama desenli" sürüm: hunt modunda yalnızca
  (satır + sütun) çift olan hücrelere ateş eder. En kısa gemi 2 hücre olduğundan
  her gemi en az bir çift hücreyi kaplar; hiçbir gemi kaçırılmaz.
* ``use_sunk_info=True`` — Ortam batan geminin hücrelerini bildirdiği için, gemi
  battığında yığında yalnızca hâlâ batmamış bir isabete komşu olan hücreler
  bırakılır (batmış geminin etrafı boşuna taranmaz). Klasik sürüm bunu yapmaz.

Kayıtlı ajanlar (``agents/__init__.py``):

=====================  ======  =============  =======================================
Ad                     parity  use_sunk_info  Açıklama
=====================  ======  =============  =======================================
hunt_target            hayır   hayır          Klasik hunt-target (DataGenetics)
hunt_target_parity     evet    hayır          Klasik + dama deseni (DataGenetics)
hunt_target_plus       evet    evet           En güçlü baseline
=====================  ======  =============  =======================================
"""

from __future__ import annotations

from ..board import Cell, ShotOutcome, ShotResult, all_cells, neighbors
from ..observation import Observation
from .base import Agent


class HuntTargetAgent(Agent):
    def __init__(self, seed: int | str | None = None, parity: bool = False,
                 use_sunk_info: bool = False, name: str | None = None):
        super().__init__(seed)
        self.parity = parity
        self.use_sunk_info = use_sunk_info
        self.name = name or ("hunt_target_parity" if parity else "hunt_target")
        self._stack: list[Cell] = []
        self._hunt_order: list[Cell] = []
        self._ready = False

    @property
    def mode(self) -> str:
        """Şu anki mod: 'target' ya da 'hunt' (arayüzde göstermek için)."""
        return "target" if self._stack else "hunt"

    def reset(self, observation: Observation, seed: int | str | None = None) -> None:
        super().reset(observation, seed)
        self._stack = []
        cells = all_cells(observation.size)
        if self.parity:
            even = [c for c in cells if (c[0] + c[1]) % 2 == 0]
            odd = [c for c in cells if (c[0] + c[1]) % 2 == 1]
            self.rng.shuffle(even)
            self.rng.shuffle(odd)
            # Listenin sonundan çekildiği için çift hücreler sona konur (önce onlar denenir).
            self._hunt_order = odd + even
        else:
            self.rng.shuffle(cells)
            self._hunt_order = cells
        self._ready = True

    def select_shot(self, observation: Observation) -> Cell:
        if not self._ready:
            self.reset(observation)
        # Target modu: yığına en son eklenen hücre.
        while self._stack:
            cell = self._stack.pop()
            if not observation.is_shot(cell):
                return cell
        # Hunt modu: rastgele sıradaki ilk ateş edilmemiş hücre.
        while self._hunt_order:
            cell = self._hunt_order.pop()
            if not observation.is_shot(cell):
                return cell
        raise RuntimeError("Ateş edilecek hücre kalmadı.")

    def update(self, outcome: ShotOutcome, observation: Observation) -> None:
        if outcome.result is ShotResult.MISS:
            return
        if outcome.result is ShotResult.SUNK and self.use_sunk_info:
            active = observation.active_hits
            self._stack = [
                cell for cell in self._stack
                if not observation.is_shot(cell)
                and any(n in active for n in neighbors(cell, observation.size))
            ]
            return
        for cell in neighbors(outcome.cell, observation.size):
            if not observation.is_shot(cell):
                self._stack.append(cell)
