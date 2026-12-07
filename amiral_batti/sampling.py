"""Monte Carlo örnekleme: gözlemlerle tutarlı filo yerleşimlerinden DÜZGÜN rastgele örnek.

Sorumlular (10. hafta): **Emir Mutlu** (örnekleyici ve 6x6'da tam sonuçla karşılaştırma),
**Furkan Aydın** (örnekleyicinin olasılıksal ajana eklenmesi, bkz. ``agents/probabilistic.py``).

Neden gerekli? 8x8'de ~20 milyon, 10x10'da ~15 milyar tutarlı yerleşim vardır; ajan her atışta
bunların hepsini sayamaz. Bunun yerine ``N`` tanesini **eşit olasılıkla** seçer ve hücre
olasılığını örneklerdeki oranla tahmin eder::

    P̂(h) = (h hücresinde gemi olan örnek sayısı) / N        standart hata ≈ √(p(1−p)/N)

Önemli olan örneklerin gerçekten düzgün dağılımlı olmasıdır. Rastgele sıralı geri izleme bunu
SAĞLAMAZ (az çözümlü dallar fazla seçilir). Bu modül kesin (tam düzgün) bir yöntem kullanır:

1. **Aktif isabet yoksa: reddetmeli örnekleme.** Her gemi kendi alanından (K1, K3, K4, K6
   uygulanmış konumlar) bağımsız ve eşit olasılıkla seçilir; gemiler çakışırsa (K2) örnek atılır.
   Kabul edilen örnekler tutarlı yerleşimler üzerinde tam olarak düzgündür.

2. **Aktif isabet varsa: isabet kapsamalı reddetmeli örnekleme** (12. hafta öncesi iyileştirme;
   önceki "çapalı" yöntemin yerini aldı, aşağıya bakın). Her tutarlı yerleşim iki parçaya tek
   biçimde ayrılır: isabetlere değen gemiler (**kapsama**: isabetlerin hepsini kaplayan, çakışmayan
   konumlar) ve isabetlere değmeyen **serbest** gemiler. Önce bütün kapsamalar sayılır (isabetleri
   en az konumla kaplanandan başlayarak sırayla kaplayan küçük bir arama). Sonra:

   * bir kapsama ``π``, serbest gemilerinin alan boyutlarının çarpımı ``B(π) = Π |D_j'|`` ile
     orantılı olasılıkla seçilir (``D_j'``: ``j``'nin isabetlere değmeyen konumları),
   * serbest gemiler ``D_j'``'den bağımsız ve eşit olasılıkla seçilir; çakışma varsa örnek atılır.

   Bir yerleşimin üretilme olasılığı ``B(π)/ΣB · Π 1/|D_j'| = 1/ΣB`` olur: bütün tutarlı
   yerleşimler için aynıdır, yani kabul edilen örnekler **tam olarak düzgündür**. Kabul oranı
   yalnızca serbest gemilerin çakışma oranına bağlıdır (10x10'da isabet sayısına göre ortalama
   %57–72), isabet sayısıyla düşmez.

   Kapsama sayısı ``max_covers``'ı aşacaksa (çok sayıda dağınık isabet) isabetlerin yalnızca bir
   kısmı (``H1``) bu yolla kaplanır; kalanların kaplanması (K5) örnekten sonra denetlenir. Ayrıştırma
   her ``H1`` için geçerli olduğundan örnekler yine tam düzgündür (testlerde sınırın her değeri için
   sınanır). Bu durumda kabul oranı düşer. Ajanın gerçek 10x10 oyunlarında bu nadirdir: 4–5 aktif
   isabetli birkaç turda olur (ana deneyin ilk 100 oyununda 962 isabetli Monte Carlo turunun 4'ü),
   kabul oranı %14–29'a iner ve 1.000 örnek yine çekilir (``results/sampler_comparison.md``). En
   kötü durum yapaydır: yalnızca iki ıskalamayla beş ayrı gemiye birer isabet varken kabul %0,4.
   İnsan gibi rastgele atışlarla kurulan 300 durumda da her seferinde 1.000 örneğe ulaşıldı. Yeterli
   örnek çıkmazsa ajan son çare yöntemine geçer.

**Neden değişti?** Önceki yöntem yalnızca bir "çapa" isabeti garanti ediyor, kalan isabetlerin
rastlantıyla kaplanmasını bekliyordu. 10x10 oyunlarında kabul oranı aktif isabet sayısıyla hızla
düştü (1 isabet %36, 3 isabet %14, 5 ve üstü %0,6); bazı turlarda 1.000 örneğe ulaşılamadı ya da
yaklaşık yönteme düşüldü. İsabet kapsamalı yöntemde kabul oranı isabet sayısına göre ortalama %57–72,
harita 1,3 (1 isabet) ile 23 kat (5 ve üstü) hızlı ve istenen örnek sayısına her turda ulaşılıyor
(``results/sampler_comparison.md``).

Doğruluk testleri: ``tests/test_sampling.py`` ve ``experiments/compare_exact_vs_sampling.py``.
"""

from __future__ import annotations

import random
import time
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass

from .board import Placement
from .csp import BattleshipCSP
from .observation import Observation
from .probability import ProbabilityMap

DEFAULT_ATTEMPTS_PER_SAMPLE = 200
"""Varsayılan deneme bütçesi: istenen her örnek için en fazla bu kadar deneme."""

DEFAULT_MAX_COVERS = 20_000
"""Sayılacak en fazla kapsama; aşılacaksa kalan isabetler örnekten sonra denetlenir."""


def _mask(cells, n: int) -> int:
    mask = 0
    for r, c in cells:
        mask |= 1 << (r * n + c)
    return mask


def _bits(mask: int) -> list[int]:
    """Bir maskedeki tek bitler (``1 << k`` biçiminde), küçükten büyüğe."""
    out = []
    while mask:
        bit = mask & -mask
        out.append(bit)
        mask ^= bit
    return out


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
                 seed: int | str | None = None, max_covers: int = DEFAULT_MAX_COVERS):
        self.csp = csp
        self.rng = rng if rng is not None else random.Random(seed)
        self.stats = SamplerStats()
        n = csp.board_size
        self._n = n
        k = self._k = len(csp.variables)
        self._placements: list[list[Placement]] = [list(csp.domains[var]) for var in csp.variables]
        masks = self._masks = [[_mask(p.cells, n) for p in items] for items in self._placements]
        hits = _mask(csp.active_hits, n)

        covers, handled = self._enumerate_covers(hits, max_covers)
        self.num_covers = len(covers)
        """Sayılan kapsama sayısı (isabet yoksa 1: boş kapsama)."""
        self.covered_hits = bin(handled).count("1")
        """Kapsamayla kesin olarak kaplanan isabet sayısı; kalanlar örnekten sonra denetlenir."""
        self._unhandled_hits = hits & ~handled
        self._free = [[j for j, m in enumerate(ms) if not m & handled] for ms in masks]
        sizes = [len(items) for items in self._free]
        self._covers: list[tuple[tuple[int, ...], int, tuple[int, ...]]] = []
        self._cumulative: list[int] = []
        total = 0
        for assign, used in covers:
            free = tuple(i for i in range(k) if assign[i] < 0)
            weight = 1
            for i in free:
                weight *= sizes[i]
            if weight:
                total += weight
                self._cumulative.append(total)
                self._covers.append((assign, used, free))
        self._total_weight = total
        self.feasible = total > 0

    # ------------------------------------------------------------------ kapsamalar
    def _enumerate_covers(self, hits: int, limit: int) -> tuple[list[tuple[tuple[int, ...], int]], int]:
        """Aktif isabetleri kaplayan bütün (gemi -> konum) kısmi atamaları.

        İsabetler en az konumla kaplanandan başlayarak sırayla işlenir; sıradaki isabet henüz
        kaplanmadıysa onu kaplayabilecek her (atanmamış gemi, konum) için dal açılır. Her kapsama
        tam bir kez üretilir (bir isabeti kaplayan gemi tektir). Bir sonraki isabetle kapsama sayısı
        ``limit``'i aşacaksa durulur; o ana kadar kaplanan isabetler ``handled`` maskesinde döner.
        """
        k, masks = self._k, self._masks
        level: list[tuple[tuple[int, ...], int]] = [((-1,) * k, 0)]
        handled = 0
        if not hits:
            return level, handled
        # Her isabeti kaplayan (gemi, konum indeksi, maske) seçenekleri bir kez çıkarılır; dallanmada
        # yalnızca bunlar taranır (bütün alanları her kısmi atama için yeniden taramaktan ~20 kat hızlı).
        options = {bit: [(i, j, m) for i in range(k) for j, m in enumerate(masks[i]) if m & bit]
                   for bit in _bits(hits)}
        for bit in sorted(options, key=lambda bit: (len(options[bit]), bit)):
            covering = options[bit]
            following: list[tuple[tuple[int, ...], int]] = []
            for assign, used in level:
                if used & bit:                                  # bu isabet zaten kaplanmış
                    following.append((assign, used))
                    continue
                for i, j, m in covering:
                    if assign[i] < 0 and not m & used:
                        new_assign = list(assign)
                        new_assign[i] = j
                        following.append((tuple(new_assign), used | m))
                if len(following) > limit:
                    return level, handled
            level = following
            handled |= bit
        return level, handled

    # ------------------------------------------------------------------ tek deneme
    def _attempt(self) -> tuple[int, ...] | None:
        """Bir öneri üretir; kabul edilirse her geminin konum indeksini, değilse None döndürür."""
        rng = self.rng
        covers = self._covers
        if len(covers) == 1:
            assign, used, free = covers[0]
        else:                                                   # B(π) ile orantılı seçim
            assign, used, free = covers[bisect_right(self._cumulative, rng.randrange(self._total_weight))]
        choice = list(assign)
        masks, free_items = self._masks, self._free
        for i in free:
            items = free_items[i]
            j = items[rng.randrange(len(items))]
            m = masks[i][j]
            if m & used:
                return None                                     # K2: çakışma
            used |= m
            choice[i] = j
        if self._unhandled_hits & ~used:
            return None                                         # K5: kaplanmayan isabet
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


__all__ = ["ConsistentLayoutSampler", "SamplerStats", "monte_carlo_map", "DEFAULT_ATTEMPTS_PER_SAMPLE",
           "DEFAULT_MAX_COVERS"]
