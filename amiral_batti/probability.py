"""Geçerli yerleşimlerden her hücrenin gemi içerme olasılığı.

Tanım (proje önerisi): bir hücrenin olasılığı, o hücreyi kaplayan geçerli
yerleşim sayısının toplam geçerli yerleşim sayısına oranıdır::

    P(h) = |{ s in S : h, s'deki bir geminin hücresi }| / |S|

Burada ``S`` gözlemlerle tutarlı bütün filo yerleşimleri (CSP çözümleri) kümesidir
ve her yerleşim eşit olası kabul edilir (tahta üretimi de düzgün dağılımlıdır).
Hesaplanan değer, *henüz batmamış* gemilerden birinin o hücrede olma olasılığıdır:

* ıskalanan ve batan gemi hücrelerinde P = 0,
* aktif (batmamış gemiye ait) isabet hücrelerinde P = 1,
* bütün hücrelerin olasılıkları toplamı = batmamış gemilerin toplam uzunluğu
  (beklenen değerin doğrusallığı; testlerde doğrulanır).

Ajan, henüz ateş edilmemiş hücreler arasında P'si en yüksek olana ateş eder
(``most_likely_cells``). Büyük tahtalarda ``S`` sayılamayacak kadar büyük olduğundan
aynı sayım, ``S``'den düzgün dağılımla çekilen Monte Carlo örnekleriyle yapılır
(``amiral_batti/sampling.py``); o durumda sonuç bir *tahmindir*.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable, Sequence

from .board import Cell, Placement, all_cells
from .csp import BacktrackingSolver, BattleshipCSP
from .observation import Observation
from .render import render_grid


class NoConsistentLayoutError(ValueError):
    """Gözlemlerle tutarlı hiçbir yerleşim yok (gözlemler çelişkili)."""


@dataclass
class ProbabilityMap:
    board_size: int
    counts: list[list[int]]   # counts[r][c]: hücreyi kaplayan yerleşim sayısı
    total: int                # toplam geçerli yerleşim sayısı

    def probability(self, cell: Cell) -> float:
        row, col = cell
        return self.counts[row][col] / self.total

    def fraction(self, cell: Cell) -> Fraction:
        """Kesin (rasyonel) olasılık; elle hesaplanan test örnekleri için."""
        row, col = cell
        return Fraction(self.counts[row][col], self.total)

    def grid(self) -> list[list[float]]:
        return [[count / self.total for count in row] for row in self.counts]

    def expected_ship_cells(self) -> float:
        """Olasılıkların toplamı = batmamış gemilerin beklenen (ve kesin) toplam uzunluğu."""
        return sum(map(sum, self.counts)) / self.total

    def most_likely_cells(self, exclude: Iterable[Cell] = ()) -> list[Cell]:
        """``exclude`` dışındaki hücrelerden olasılığı en yüksek olanlar (eşitlikler dahil)."""
        excluded = set(exclude)
        candidates = [c for c in all_cells(self.board_size) if c not in excluded]
        if not candidates:
            return []
        best = max(self.counts[r][c] for r, c in candidates)
        return [(r, c) for r, c in candidates if self.counts[r][c] == best]

    def to_text(self, obs: Observation | None = None, decimals: int = 2) -> str:
        """Olasılık ızgarası; ``obs`` verilirse ateş edilmiş hücreler sembolle gösterilir."""
        from .render import SYMBOLS

        def text(cell: Cell) -> str:
            if obs is not None and obs.is_shot(cell):
                return SYMBOLS[obs.state_of(cell)]
            return f"{self.probability(cell):.{decimals}f}"

        return render_grid(self.board_size, text)


def cell_probabilities(solutions: Iterable[Sequence[Placement]], board_size: int) -> ProbabilityMap:
    """Geçerli yerleşimlerden (CSP çözümlerinden) hücre olasılıklarını hesaplar.

    ``solutions`` her biri bir filo yerleşimi (``Placement`` dizisi) olan bir
    yinelenebilirdir; üreteç (generator) de olabilir, bellekte tutulmaz.
    """
    counts = [[0] * board_size for _ in range(board_size)]
    total = 0
    for solution in solutions:
        total += 1
        for placement in solution:
            for row, col in placement.cells:
                counts[row][col] += 1
    if total == 0:
        raise NoConsistentLayoutError("Gözlemlerle tutarlı hiçbir gemi yerleşimi bulunamadı.")
    return ProbabilityMap(board_size, counts, total)


def probability_map(obs: Observation, limit: int | None = None) -> ProbabilityMap:
    """Gözlemden CSP kurar, bütün çözümleri bulur ve olasılık haritasını döndürür.

    Küçük tahtalar (6x6) ya da oyunun ileri aşamaları için uygundur. ``limit``
    verilirse yalnızca ilk ``limit`` çözüm kullanılır (sonuç yaklaşık olur).
    """
    solver = BacktrackingSolver(BattleshipCSP.from_observation(obs))
    return cell_probabilities(solver.solutions(limit), obs.size)


def most_likely_cell(pmap: ProbabilityMap, obs: Observation, rng: random.Random | None = None) -> Cell:
    """Ateş edilmemiş hücreler arasında en olası olanı seçer (eşitlikte rastgele ya da ilk)."""
    best = pmap.most_likely_cells(exclude=obs.shot_cells)
    if not best:
        raise ValueError("Ateş edilecek hücre kalmadı.")
    return rng.choice(best) if rng is not None else best[0]
