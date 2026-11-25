"""Geri izlemeli (backtracking) CSP çözücü: gözlemlerle tutarlı BÜTÜN yerleşimleri bulur.

Algoritma (AIMA Bölüm 6.3, BACKTRACKING-SEARCH'in bütün çözümleri sayan hâli)::

    ARA(atama, alanlar):
        eğer bütün değişkenler atandıysa:
            K5 (isabet kapsama) sağlanıyorsa atamayı çözüm olarak ver
            dön
        X <- en az değeri kalan değişken (MRV sezgiseli)
        X'in alanındaki her konum p için:
            atama[X] = p
            ileri kontrol: atanmamış değişkenlerin alanından p ile çakışan
                           konumları çıkar (K2); bir alan boşalırsa geri dön
            kapsama budaması: kaplanmamış bir isabeti kalan hiçbir konum
                              kaplayamıyorsa geri dön (K5)
            ARA(atama, yeni alanlar)
            atama[X]'i geri al  (geri izleme)

Uygulama ayrıntıları:

* **Bit maskeleri:** Her konum, kapladığı hücrelerin bitleri 1 olan bir tam sayıyla
  temsil edilir (hücre ``(r, c)`` -> bit ``r * n + c``). Çakışma testi tek bir
  ``&`` işlemine iner; bu Python'da çözücüyü belirgin biçimde hızlandırır.
* **Simetri kırma:** Aynı uzunluktaki gemiler (ör. 6x6'daki iki 2'lik gemi)
  birbirinin yerine geçebilir; ``A=x, B=y`` ile ``A=y, B=x`` aynı filo yerleşimidir.
  Aynı uzunluktaki gemilere konum sırası (küçük indeksli değişken -> küçük konum
  numarası) şartı konur; böylece her farklı yerleşim tam bir kez sayılır. Bu,
  olasılık oranlarını değiştirmez, işi ise yarıya (k özdeş gemide k!'e) böler.
* ``forward_checking=False`` ve ``use_mrv=False`` seçenekleri, yöntemlerin etkisini
  (düğüm sayısı ve süre) karşılaştırmak için vardır.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from itertools import islice
from typing import Iterator

from ..board import Placement, all_placements
from .model import BattleshipCSP

Item = tuple[int, int, Placement]
"""Alan elemanı: (bit maskesi, simetri sırası için konum numarası, konum)."""

Solution = tuple[Placement, ...]
"""Bir çözüm: ``csp.variables`` sırasıyla her geminin konumu."""


@dataclass
class SolverStats:
    nodes: int = 0          # denenen atama sayısı (arama ağacındaki düğümler)
    pruned: int = 0         # ileri kontrol / kapsama budamasıyla kesilen dallar
    solutions: int = 0      # bulunan çözüm sayısı
    elapsed_ms: float = 0.0


class BacktrackingSolver:
    def __init__(self, csp: BattleshipCSP, *, symmetry_breaking: bool = True,
                 use_mrv: bool = True, forward_checking: bool = True):
        self.csp = csp
        self.symmetry_breaking = symmetry_breaking
        self.use_mrv = use_mrv
        self.forward_checking = forward_checking
        self.stats = SolverStats()

        n = csp.board_size
        self._n_vars = len(csp.variables)
        self._lengths = [var.length for var in csp.variables]
        self._hits_mask = self._mask(csp.active_hits, n)
        self._domains: dict[int, list[Item]] = {}
        for var in csp.variables:
            order = {p: k for k, p in enumerate(all_placements(n, var.length))}
            self._domains[var.index] = [(self._mask(p.cells, n), order[p], p) for p in csp.domains[var]]
        # Simetri kırma için aynı uzunluktaki diğer değişkenler.
        self._twins: dict[int, tuple[int, ...]] = {
            i: tuple(j for j in range(self._n_vars) if j != i and self._lengths[j] == self._lengths[i])
            if symmetry_breaking else ()
            for i in range(self._n_vars)
        }

    @staticmethod
    def _mask(cells, n: int) -> int:
        mask = 0
        for r, c in cells:
            mask |= 1 << (r * n + c)
        return mask

    # ------------------------------------------------------------------ genel arayüz
    def solutions(self, limit: int | None = None) -> Iterator[Solution]:
        """Bütün çözümleri (en fazla ``limit`` tane) sırayla üretir."""
        self.stats = SolverStats()
        start = time.perf_counter()
        try:
            generator = self._search(tuple(range(self._n_vars)), dict(self._domains), 0, {})
            for solution in islice(generator, limit):
                self.stats.solutions += 1
                yield solution
        finally:
            self.stats.elapsed_ms = (time.perf_counter() - start) * 1000.0

    def solve_all(self, limit: int | None = None) -> list[Solution]:
        return list(self.solutions(limit))

    def first_solution(self) -> Solution | None:
        return next(iter(self.solutions(limit=1)), None)

    def count(self) -> int:
        """Çözüm sayısını, çözümleri tek tek üretmeden sayar (son değişkende kısayol)."""
        self.stats = SolverStats()
        start = time.perf_counter()
        total = self._count(tuple(range(self._n_vars)), dict(self._domains), 0, {})
        self.stats.solutions = total
        self.stats.elapsed_ms = (time.perf_counter() - start) * 1000.0
        return total

    # ------------------------------------------------------------------ yardımcılar
    def _select(self, unassigned: tuple[int, ...], domains: dict[int, list[Item]]) -> int:
        if not self.use_mrv:
            return unassigned[0]
        # MRV: en küçük alan; eşitlikte uzun gemi (daha kısıtlayıcı) önce.
        return min(unassigned, key=lambda v: (len(domains[v]), -self._lengths[v], v))

    def _symmetry_ok(self, var: int, order: int, assignment: dict[int, Item]) -> bool:
        for twin in self._twins[var]:
            item = assignment.get(twin)
            if item is None:
                continue
            if twin < var and not item[1] < order:
                return False
            if twin > var and not order < item[1]:
                return False
        return True

    def _forward_check(self, var: int, item: Item, rest: tuple[int, ...],
                       domains: dict[int, list[Item]], used: int) -> dict[int, list[Item]] | None:
        """``var = item`` atamasından sonra kalan alanları budar; çıkmaz varsa None."""
        new_domains = dict(domains)
        order = item[1]
        twins = self._twins[var]
        for other in rest:
            if other in twins:
                if other > var:
                    filtered = [it for it in domains[other] if not it[0] & used and it[1] > order]
                else:
                    filtered = [it for it in domains[other] if not it[0] & used and it[1] < order]
            else:
                filtered = [it for it in domains[other] if not it[0] & used]
            if not filtered:
                return None
            new_domains[other] = filtered
        uncovered = self._hits_mask & ~used
        if uncovered:
            reachable = 0
            for other in rest:
                for it in new_domains[other]:
                    reachable |= it[0]
            if uncovered & ~reachable:
                return None
        return new_domains

    def _expand(self, var: int, item: Item, rest, domains, used, assignment):
        """Bir atamayı dener; geçerliyse (yeni alanlar, yeni maske), değilse None döndürür."""
        mask, order, _ = item
        self.stats.nodes += 1
        if self.forward_checking:
            new_used = used | mask
            new_domains = self._forward_check(var, item, rest, domains, new_used)
            if new_domains is None:
                self.stats.pruned += 1
                return None
            return new_domains, new_used
        if mask & used or not self._symmetry_ok(var, order, assignment):
            self.stats.pruned += 1
            return None
        return domains, used | mask

    # ------------------------------------------------------------------ arama
    def _search(self, unassigned, domains, used, assignment) -> Iterator[Solution]:
        if not unassigned:
            if not self._hits_mask & ~used:                      # K5
                yield tuple(assignment[i][2] for i in range(self._n_vars))
            return
        var = self._select(unassigned, domains)
        rest = tuple(v for v in unassigned if v != var)
        for item in domains[var]:
            expanded = self._expand(var, item, rest, domains, used, assignment)
            if expanded is None:
                continue
            new_domains, new_used = expanded
            assignment[var] = item
            yield from self._search(rest, new_domains, new_used, assignment)
            del assignment[var]

    def _count(self, unassigned, domains, used, assignment) -> int:
        if not unassigned:
            return 0 if self._hits_mask & ~used else 1
        if len(unassigned) == 1 and self.forward_checking:
            # Son değişkenin alanı zaten budanmış: yalnızca K5'i sağlayanları say.
            uncovered = self._hits_mask & ~used
            items = domains[unassigned[0]]
            self.stats.nodes += len(items)
            if not uncovered:
                return len(items)
            return sum(1 for it in items if it[0] & uncovered == uncovered)
        var = self._select(unassigned, domains)
        rest = tuple(v for v in unassigned if v != var)
        total = 0
        for item in domains[var]:
            expanded = self._expand(var, item, rest, domains, used, assignment)
            if expanded is None:
                continue
            new_domains, new_used = expanded
            assignment[var] = item
            total += self._count(rest, new_domains, new_used, assignment)
            del assignment[var]
        return total


def solve(csp: BattleshipCSP, limit: int | None = None, **options) -> list[Solution]:
    """Kısayol: ``csp`` için bütün çözümleri liste olarak döndürür."""
    return BacktrackingSolver(csp, **options).solve_all(limit)
