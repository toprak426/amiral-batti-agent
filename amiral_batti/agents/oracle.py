"""Üst sınır (oracle) ajanı.

Sorumlu: **Bertuğ Has** (9. hafta).

Proje önerisindeki tanım: *bir gemiye ilk kez isabet ettiğinde o geminin tamamı kendisine
açıklanır. Gemileri yine kendisi bulmak zorundadır; yalnızca bitirme kısmı hilelidir.*

* **Arama (hunt):** olasılıksal ajanla aynıdır (tam sayım ya da Monte Carlo ile en olası hücre).
  Böylece oracle, ana yöntemin "bulma" becerisini paylaşır ve fark yalnızca bitirmeden gelir.
* **Bitirme:** ilk isabette oyun döngüsü geminin bütün hücrelerini ``reveal`` ile bildirir; ajan
  kalan hücrelere doğrudan ateş eder, hiç boş atış yapmaz.

Bu yüzden oracle'ın atış sayısı = arama sırasındaki ıskalamalar + toplam gemi hücresi sayısıdır.
Bir ajanın ulaşabileceği en iyi değere yakın bir **üst sınır** verir; ana yöntemin baseline ile
oracle arasındaki farkın ne kadarını kapattığı bu sayede ölçülür (``experiment.gap_closed``).

Ajan arayüzündeki TEK istisnadır: ``uses_oracle = True`` olan ajana oyun döngüsü
(``game.GameSession.step``) gizli tahtadan bilgi verir. Diğer bütün ajanlar yalnızca gözlemi görür.
"""

from __future__ import annotations

from ..board import Cell, Placement
from ..observation import Observation
from .probabilistic import ProbabilisticAgent


class OracleAgent(ProbabilisticAgent):
    name = "oracle"
    uses_oracle = True

    def __init__(self, seed: int | str | None = None, name: str | None = None, **options):
        super().__init__(seed, name=name, **options)
        self._targets: list[Cell] = []
        self.revealed_shots = 0

    @property
    def mode(self) -> str:
        if self._targets:
            return "gemi açıklandı, bitiriliyor (oracle)"
        return super().mode

    def reset(self, observation: Observation, seed: int | str | None = None) -> None:
        super().reset(observation, seed)
        self._targets = []
        self.revealed_shots = 0

    def reveal(self, ship: Placement) -> None:
        """Oyun döngüsü, bir gemiye ilk isabette geminin yerini bildirir."""
        for cell in ship.cells:
            if cell not in self._targets:
                self._targets.append(cell)

    def select_shot(self, observation: Observation) -> Cell:
        while self._targets:
            cell = self._targets.pop(0)
            if not observation.is_shot(cell):
                self.revealed_shots += 1
                return cell
        return super().select_shot(observation)


__all__ = ["OracleAgent"]
