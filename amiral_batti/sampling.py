"""Monte Carlo örnekleme: gözlemlerle tutarlı filo yerleşimlerinden DÜZGÜN rastgele örnek.

Sorumlular (10. hafta): **Emir Mutlu** (örnekleyici ve 6x6'da tam sonuçla karşılaştırma),
**Furkan Aydın** (örnekleyicinin olasılıksal ajana eklenmesi, bkz. ``agents/probabilistic.py``).

Neden gerekli? 8x8'de ~20 milyon, 10x10'da ~15 milyar tutarlı yerleşim vardır; ajan her atışta
bunların hepsini sayamaz. Bunun yerine ``N`` tanesini **eşit olasılıkla** seçer ve hücre
olasılığını örneklerdeki oranla tahmin eder::

    P̂(h) = (h hücresinde gemi olan örnek sayısı) / N        standart hata ≈ √(p(1−p)/N)

Önemli olan örneklerin gerçekten düzgün dağılımlı olmasıdır. Rastgele sıralı geri izleme bunu
SAĞLAMAZ (az çözümlü dallar fazla seçilir). Bu modül iki kesin yöntem kullanır:

1. **Aktif isabet yoksa: reddetmeli örnekleme.** Her gemi kendi alanından (K1, K3, K4, K6
   uygulanmış konumlar) bağımsız ve eşit olasılıkla seçilir; gemiler çakışırsa (K2) örnek atılır.
   Kabul edilen örnekler tutarlı yerleşimler üzerinde tam olarak düzgündür.

2. **Aktif isabet varsa: çapalı reddetmeli örnekleme.** Rastgele seçilen yerleşimlerin isabeti
   kaplama şansı düşük olduğundan önce bir "çapa" isabet ``h`` seçilir (en az konumla kaplanan
   isabet). Her tutarlı yerleşimde ``h``'yi tam olarak BİR gemi kaplar (gemiler çakışamaz).
   Öneri: ``h``'yi kaplayabilen gemilerden biri (``i``) eşit olasılıkla seçilir, ``h``'yi kaplayan
   konumlarından biri eşit olasılıkla seçilir, diğer gemiler kendi alanlarından eşit olasılıkla
   seçilir. Bir yerleşimin bu öneriyle üretilme olasılığı ``|D_i| / |D_i^h|`` ile orantılıdır
   (``D_i^h``: ``i``'nin ``h``'yi kaplayan konumları). Bu yüzden öneri, ``(|D_i^h|/|D_i|) / max``
   olasılıkla kabul edilir; çarpım her yerleşim için sabit olur, yani kabul edilen örnekler yine
   **tam olarak düzgündür**. Kalan isabetlerin kaplanması (K5) ve çakışmama (K2) ayrıca denetlenir.

Doğruluk testleri: ``tests/test_sampling.py`` ve ``experiments/compare_exact_vs_sampling.py``.
"""

from __future__ import annotations

import random
import time
from collections import Counter
from dataclasses import dataclass

from .board import Placement
from .csp import BattleshipCSP
from .observation import Observation
from .probability import ProbabilityMap

DEFAULT_ATTEMPTS_PER_SAMPLE = 200
"""Varsayılan deneme bütçesi: istenen her örnek için en fazla bu kadar deneme."""


def _mask(cells, n: int) -> int:
    mask = 0
    for r, c in cells:
        mask |= 1 << (r * n + c)
    return mask


@dataclass
class SamplerStats:
    attempts: int = 0
    accepted: int = 0
    elapsed_ms: float = 0.0

    @property
    def acceptance_rate(self) -> float:
        return self.accepted / self.attempts if self.attempts else 0.0


class ConsistentLayoutSampler:
    """Bir CSP'nin çözümlerinden (tutarlı filo yerleşimleri) düzgün rastgele örnek üretir."""

    def __init__(self, csp: BattleshipCSP, rng: random.Random | None = None,
                 seed: int | str | None = None):
        self.csp = csp
        self.rng = rng if rng is not None else random.Random(seed)
        self.stats = SamplerStats()
        n = csp.board_size
        self._n = n
        self._k = len(csp.variables)
        self._placements: list[list[Placement]] = [list(csp.domains[var]) for var in csp.variables]
        self._masks: list[list[int]] = [[_mask(p.cells, n) for p in items] for items in self._placements]
        self._hits = _mask(csp.active_hits, n)
        self.feasible = all(self._masks)
        self.anchor = None
        if self._hits and self.feasible:
            best = None
            for cell in sorted(csp.active_hits):
                bit = 1 << (cell[0] * n + cell[1])
                covering = sum(1 for masks in self._masks for m in masks if m & bit)
                if best is None or covering < best[0]:
                    best = (covering, cell, bit)
            _, self.anchor, bit = best
            self._anchor_idx = [[j for j, m in enumerate(masks) if m & bit] for masks in self._masks]
            self._eligible = [i for i in range(self._k) if self._anchor_idx[i]]
            self._ratio = [len(self._anchor_idx[i]) / len(self._masks[i]) for i in range(self._k)]
            if self._eligible:
                self._max_ratio = max(self._ratio[i] for i in self._eligible)
            else:
                self.feasible = False

    # ------------------------------------------------------------------ tek deneme
    def _attempt(self) -> tuple[int, ...] | None:
        """Bir öneri üretir; kabul edilirse her geminin konum indeksini, değilse None döndürür."""
        rng = self.rng
        masks = self._masks
        k = self._k
        choice = [0] * k
        if self.anchor is None:
            used = 0
            for i in range(k):
                ms = masks[i]
                j = rng.randrange(len(ms))
                m = ms[j]
                if m & used:
                    return None
                used |= m
                choice[i] = j
            return tuple(choice)

        a = self._eligible[rng.randrange(len(self._eligible))]
        ratio = self._ratio[a]
        if ratio < self._max_ratio and rng.random() * self._max_ratio >= ratio:
            return None                                   # düzgünlüğü sağlayan kabul/ret adımı
        idx = self._anchor_idx[a]
        j = idx[rng.randrange(len(idx))]
        choice[a] = j
        used = masks[a][j]
        for i in range(k):
            if i == a:
                continue
            ms = masks[i]
            j = rng.randrange(len(ms))
            m = ms[j]
            if m & used:
                return None                               # K2: çakışma
            used |= m
            choice[i] = j
        if self._hits & ~used:
            return None                                   # K5: kaplanmayan isabet
        return tuple(choice)

    # ------------------------------------------------------------------ genel arayüz
    def sample_indices(self, n_samples: int, max_attempts: int | None = None) -> list[tuple[int, ...]]:
        """En fazla ``n_samples`` örnek (konum indeksleri); bütçe biterse daha az olabilir."""
        if max_attempts is None:
            max_attempts = DEFAULT_ATTEMPTS_PER_SAMPLE * n_samples
        out: list[tuple[int, ...]] = []
        start = time.perf_counter()
        attempts = 0
        if self.feasible:
            attempt = self._attempt
            while len(out) < n_samples and attempts < max_attempts:
                attempts += 1
                result = attempt()
                if result is not None:
                    out.append(result)
        self.stats.attempts += attempts
        self.stats.accepted += len(out)
        self.stats.elapsed_ms += (time.perf_counter() - start) * 1000.0
        return out

    def sample(self, n_samples: int, max_attempts: int | None = None) -> list[tuple[Placement, ...]]:
        """Örnekleri ``Placement`` demetleri olarak döndürür (``csp.variables`` sırasıyla)."""
        return [tuple(self._placements[i][j] for i, j in enumerate(choice))
                for choice in self.sample_indices(n_samples, max_attempts)]

    def probability_map(self, n_samples: int, max_attempts: int | None = None) -> ProbabilityMap | None:
        """Örneklerden hücre olasılığı tahmini; hiç örnek bulunamazsa None."""
        samples = self.sample_indices(n_samples, max_attempts)
        if not samples:
            return None
        per_placement: Counter = Counter()
        for choice in samples:
            for i, j in enumerate(choice):
                per_placement[(i, j)] += 1
        counts = [[0] * self._n for _ in range(self._n)]
        for (i, j), times in per_placement.items():
            for r, c in self._placements[i][j].cells:
                counts[r][c] += times
        return ProbabilityMap(self._n, counts, len(samples))


def monte_carlo_map(obs: Observation, n_samples: int = 1000, seed: int | str | None = None,
                    rng: random.Random | None = None,
                    max_attempts: int | None = None) -> tuple[ProbabilityMap | None, SamplerStats]:
    """Gözlemden Monte Carlo olasılık haritası ve örnekleme istatistikleri."""
    sampler = ConsistentLayoutSampler(BattleshipCSP.from_observation(obs), rng=rng, seed=seed)
    return sampler.probability_map(n_samples, max_attempts), sampler.stats


__all__ = ["ConsistentLayoutSampler", "SamplerStats", "monte_carlo_map", "DEFAULT_ATTEMPTS_PER_SAMPLE"]
