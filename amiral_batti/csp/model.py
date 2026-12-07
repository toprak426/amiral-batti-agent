"""Gemi yerleşimlerinin kısıt tatmini problemi (CSP) olarak modellenmesi.

Bir CSP üç bileşenden oluşur (Russell & Norvig, AIMA 4. baskı, Bölüm 6):

**Değişkenler (X)**
    Henüz batmamış her gemi için bir değişken: ``S1, S2, ...`` (uzunluğa göre
    büyükten küçüğe). Batan gemiler değişken değildir; konumları bellidir.

**Alanlar (D)**
    ``S_i`` değişkeninin alanı, ``l_i`` uzunluğundaki bir geminin tahtadaki bütün
    yatay ve dikey konumlarıdır (``n x n`` tahtada ``2 * n * (n - l_i + 1)`` konum).
    Tekli (unary) kısıtlar alan oluşturulurken uygulanır (düğüm tutarlılığı).

**Kısıtlar (C)**

==========  =====================  =======  ===============================================
Kod         Ad                     Tür      Tanım
==========  =====================  =======  ===============================================
K1          Sığma                  tekli    Gemi tahtanın dışına taşmaz.
K2          Çakışmama              ikili    İki gemi aynı hücreyi paylaşmaz.
K3          Iskalama               tekli    Gemi ıskalanan hiçbir hücreden geçmez.
K4          Batık gemi             tekli    Batan gemilerin hücreleri doludur; başka gemi giremez.
K5          İsabet kapsama         global   Batmamış gemilere ait her isabet hücresini en az
                                            bir gemi kaplar.
K6          Batmamışlık            tekli    Batmamış bir geminin bütün hücreleri isabet almış
                                            olamaz (öyle olsaydı ortam "battı" derdi).
==========  =====================  =======  ===============================================

Bir **çözüm**, her değişkene bütün kısıtları sağlayan bir konum atamasıdır; yani
gözlemlerle çelişmeyen bir filo yerleşimidir. Bir hücrenin gemi içerme olasılığı,
o hücreyi kaplayan çözüm sayısının toplam çözüm sayısına oranıdır
(bkz. ``probability.py``).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from ..board import Cell, Placement, all_placements, cell_to_label, in_bounds
from ..observation import Observation
from ..utils import fmt_int


@dataclass(frozen=True)
class ShipVariable:
    """Bir CSP değişkeni: henüz batmamış bir gemi."""

    index: int
    length: int

    @property
    def name(self) -> str:
        return f"S{self.index + 1}"

    def __str__(self) -> str:
        return f"{self.name} (uzunluk {self.length})"


class BattleshipCSP:
    """Bir gözlem anındaki Amiral Battı CSP'si."""

    def __init__(self, board_size: int, ship_lengths: Iterable[int],
                 misses: Iterable[Cell] = (), hits: Iterable[Cell] = (),
                 sunk_ships: Iterable[Placement] = ()):
        self.board_size = board_size
        self.misses = frozenset(misses)
        self.sunk_ships = tuple(sunk_ships)
        self.sunk_cells = frozenset(c for p in self.sunk_ships for c in p.cells)
        all_hits = frozenset(hits)
        self.active_hits = all_hits - self.sunk_cells
        self.blocked = self.misses | self.sunk_cells
        self._validate(all_hits)

        lengths = sorted(ship_lengths, reverse=True)
        self.variables: tuple[ShipVariable, ...] = tuple(
            ShipVariable(i, length) for i, length in enumerate(lengths))
        self.domains: dict[ShipVariable, list[Placement]] = {
            var: [p for p in all_placements(board_size, var.length) if self.satisfies_unary(p)]
            for var in self.variables
        }

    def _validate(self, all_hits: frozenset[Cell]) -> None:
        for cell in self.misses | all_hits:
            if not in_bounds(cell, self.board_size):
                raise ValueError(f"Tahta dışında gözlem: {cell}")
        if self.misses & all_hits:
            raise ValueError("Bir hücre hem ıskalama hem isabet olamaz.")
        for ship in self.sunk_ships:
            if not ship.fits(self.board_size):
                raise ValueError(f"Batan gemi tahtaya sığmıyor: {ship.label}")
            if self.misses.intersection(ship.cells):
                raise ValueError(f"Batan gemi ıskalanan bir hücreden geçiyor: {ship.label}")

    @classmethod
    def from_observation(cls, obs: Observation) -> "BattleshipCSP":
        """Oyunun o anki gözleminden CSP kurar (yalnızca batmamış gemiler değişkendir)."""
        return cls(obs.size, obs.remaining_ship_lengths, obs.misses, obs.hits, obs.sunk_ships)

    # ------------------------------------------------------------------ kısıtlar
    def satisfies_unary(self, placement: Placement) -> bool:
        """K1, K3, K4 ve K6 tekli kısıtları."""
        if not placement.fits(self.board_size):                       # K1
            return False
        cells = placement.cells
        if any(cell in self.blocked for cell in cells):               # K3, K4
            return False
        if all(cell in self.active_hits for cell in cells):           # K6
            return False
        return True

    @staticmethod
    def no_overlap(first: Placement, second: Placement) -> bool:
        """K2 ikili kısıtı."""
        return not first.overlaps(second)

    def covers_hits(self, placements: Sequence[Placement]) -> bool:
        """K5 global kısıtı: batmamış gemilere ait bütün isabetler kaplanıyor mu?"""
        covered = {cell for p in placements for cell in p.cells}
        return self.active_hits <= covered

    def is_solution(self, assignment: Sequence[Placement]) -> bool:
        """Tam bir atamanın bütün kısıtları sağlayıp sağlamadığını sınar.

        ``assignment[i]``, ``variables[i]`` değişkeninin değeridir. Çözücüden
        bağımsız bu kontrol, testlerde çözücünün doğruluğunu sınamak için kullanılır.
        """
        if len(assignment) != len(self.variables):
            return False
        for var, placement in zip(self.variables, assignment):
            if placement.length != var.length or not self.satisfies_unary(placement):
                return False
        for i in range(len(assignment)):
            for j in range(i + 1, len(assignment)):
                if not self.no_overlap(assignment[i], assignment[j]):
                    return False
        return self.covers_hits(assignment)

    # ------------------------------------------------------------------ bilgi
    def domain_sizes(self) -> dict[str, int]:
        return {var.name: len(self.domains[var]) for var in self.variables}

    def search_space_size(self) -> int:
        """Alanların çarpımı: kısıtlar uygulanmadan önceki aday atama sayısı."""
        total = 1
        for var in self.variables:
            total *= len(self.domains[var])
        return total

    def describe(self) -> str:
        """CSP'nin okunabilir özeti (sunum ve rapor için)."""
        def labels(cells) -> str:
            return ", ".join(sorted((cell_to_label(c) for c in cells), key=lambda s: (s[0], int(s[1:])))) or "-"

        lines = [
            f"Tahta: {self.board_size}x{self.board_size}",
            f"Iskalanan hücreler (K3): {labels(self.misses)}",
            f"Aktif isabetler (K5): {labels(self.active_hits)}",
            f"Batan gemiler (K4): {', '.join(p.label for p in self.sunk_ships) or '-'}",
            "Değişkenler ve alan boyutları (K1, K3, K4, K6 uygulandıktan sonra):",
        ]
        for var in self.variables:
            full = len(all_placements(self.board_size, var.length))
            lines.append(f"  {var}: {len(self.domains[var])} / {full} konum")
        lines.append(f"Alanların çarpımı (budamadan önceki arama uzayı): {fmt_int(self.search_space_size())}")
        return "\n".join(lines)
