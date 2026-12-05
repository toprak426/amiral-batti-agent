"""Olasılıksal ajan (projenin ana yöntemi).

Her turda (``docs/04_olasilik_yontemi.md`` §1.3)::

    CSP  <- BattleshipCSP.from_observation(gözlem)
    S    <- CSP'nin gözlemlerle tutarlı bütün çözümleri       (geri izlemeli çözücü)
    P    <- cell_probabilities(S)                             (hücre olasılıkları)
    ateş <- ateş edilmemiş hücreler arasında P'si en yüksek olan (eşitlikte tohumlu rastgele)

Ajanda ayrıca "hunt" ve "target" modu yazılı değildir: isabet yokken olasılık tahtanın
ortasında yoğunlaşır, isabet olunca isabetin komşuları kendiliğinden öne çıkar.

**Tam sayım ve sınırları.** 6x6'da boş tahtada bile 56.824 yerleşim vardır ve tam sayım
saniyenin altında biter. 8x8 (≈ 20 milyon) ve 10x10'da (≈ 15 milyar) oyunun başında tam sayım
imkânsızdır. Ajan bu yüzden iki koruma kullanır:

1. Alanların çarpımı (budamadan önceki arama uzayı) ``max_search_space``'i aşıyorsa tam sayım
   hiç denenmez.
2. Denenirse çözümler sayılırken ``max_solutions`` aşıldığı anda sayım kesilir.

Bu iki durumda o turda **yaklaşık yöntem** kullanılır: DataGenetics'teki gibi her batmamış gemi
için uygun konumlar *bağımsız* sayılır (gemilerin çakışması dikkate alınmaz); aktif isabet
varsa yalnızca isabetten geçen konumlar, geçtiği isabet sayısıyla ağırlıklandırılarak sayılır.
Bu geçici bir köprüdür; 10. haftada yerini düzgün Monte Carlo örneklemesi alacaktır.
Oyun ilerleyip yerleşim sayısı düştükçe ajan kendiliğinden tam sayıma geçer.
"""

from __future__ import annotations

from ..board import Cell
from ..csp import BacktrackingSolver, BattleshipCSP
from ..observation import Observation
from ..probability import NoConsistentLayoutError, ProbabilityMap
from .base import Agent

EXACT = "exact"
APPROX = "approx"

METHOD_LABELS = {EXACT: "tam sayım (CSP)", APPROX: "yaklaşık (bağımsız gemi yoğunluğu)"}

HIT_WEIGHT = 20
"""Yaklaşık yöntemde bir konumun geçtiği her aktif isabet için ağırlık çarpanı."""


class _SolutionLimitExceeded(Exception):
    pass


class ProbabilisticAgent(Agent):
    """CSP + hücre olasılığı ile en olası hücreye ateş eden ajan."""

    name = "probabilistic"

    # Boş tahta haritası her oyunda aynıdır: (boyut, gemiler, sınırlar) başına bir kez hesaplanır.
    _empty_board_cache: dict[tuple, tuple[str, ProbabilityMap]] = {}

    def __init__(self, seed: int | str | None = None, max_solutions: int = 200_000,
                 max_search_space: int = 50_000_000, name: str | None = None):
        super().__init__(seed)
        self.max_solutions = max_solutions
        self.max_search_space = max_search_space
        if name:
            self.name = name
        self.last_map: ProbabilityMap | None = None
        self.last_method: str | None = None
        self.method_counts: dict[str, int] = {EXACT: 0, APPROX: 0}

    # ------------------------------------------------------------------ arayüz
    @property
    def mode(self) -> str:
        """Son kararda kullanılan yöntem (demo arayüzünde gösterilir)."""
        if self.last_method is None:
            return "-"
        text = METHOD_LABELS[self.last_method]
        if self.last_method == EXACT and self.last_map is not None:
            count = f"{self.last_map.total:,}".replace(",", ".")
            text += f", {count} yerleşim"
        return text

    def reset(self, observation: Observation, seed: int | str | None = None) -> None:
        super().reset(observation, seed)
        self.last_map = None
        self.last_method = None
        self.method_counts = {EXACT: 0, APPROX: 0}

    def select_shot(self, observation: Observation) -> Cell:
        method, pmap = self.compute_map(observation)
        self.last_map, self.last_method = pmap, method
        self.method_counts[method] += 1
        best = pmap.most_likely_cells(exclude=observation.shot_cells)
        if not best:
            raise RuntimeError("Ateş edilecek hücre kalmadı.")
        return self.rng.choice(best)

    # ------------------------------------------------------------------ olasılık haritası
    def compute_map(self, observation: Observation) -> tuple[str, ProbabilityMap]:
        """Gözlem için (yöntem, olasılık haritası) döndürür."""
        if observation.num_shots == 0:
            key = (observation.size, observation.ship_lengths, self.max_solutions, self.max_search_space)
            cached = self._empty_board_cache.get(key)
            if cached is None:
                cached = self._compute(observation)
                self._empty_board_cache[key] = cached
            return cached
        return self._compute(observation)

    def _compute(self, observation: Observation) -> tuple[str, ProbabilityMap]:
        csp = BattleshipCSP.from_observation(observation)
        if csp.search_space_size() <= self.max_search_space:
            try:
                return EXACT, self._exact_map(csp)
            except _SolutionLimitExceeded:
                pass
        return APPROX, self._approx_map(csp)

    def _exact_map(self, csp: BattleshipCSP) -> ProbabilityMap:
        """Bütün çözümlerden kesin harita; ``max_solutions`` aşılırsa kesilir."""
        n = csp.board_size
        counts = [[0] * n for _ in range(n)]
        total = 0
        for solution in BacktrackingSolver(csp).solutions():
            total += 1
            if total > self.max_solutions:
                raise _SolutionLimitExceeded
            for placement in solution:
                for row, col in placement.cells:
                    counts[row][col] += 1
        if total == 0:
            raise NoConsistentLayoutError("Gözlemlerle tutarlı hiçbir gemi yerleşimi bulunamadı.")
        return ProbabilityMap(n, counts, total)

    @staticmethod
    def _approx_map(csp: BattleshipCSP) -> ProbabilityMap:
        """Bağımsız gemi yoğunluğu (DataGenetics tarzı).

        Değerler gerçek olasılık değil, en yüksek hücre 1 olacak biçimde ölçeklenmiş göreli ağırlıktır;
        ajan yalnızca sıralamayı kullanır.
        """
        n = csp.board_size
        hits = csp.active_hits
        counts = [[0] * n for _ in range(n)]
        for var in csp.variables:
            for placement in csp.domains[var]:
                covered = sum(1 for cell in placement.cells if cell in hits)
                if hits and not covered:
                    continue          # hedef modu: yalnızca isabetten geçen konumlar
                weight = HIT_WEIGHT ** covered
                for row, col in placement.cells:
                    counts[row][col] += weight
        if not any(map(any, counts)):
            # İsabetlerden geçen konum kalmadıysa (beklenmez) bütün konumlara dön.
            for var in csp.variables:
                for placement in csp.domains[var]:
                    for row, col in placement.cells:
                        counts[row][col] += 1
        total = max(max(max(row) for row in counts), 1)
        return ProbabilityMap(n, counts, total)


__all__ = ["ProbabilisticAgent", "EXACT", "APPROX", "METHOD_LABELS"]
