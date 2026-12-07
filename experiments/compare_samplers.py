"""Monte Carlo örnekleyicinin iyileştirilmesi: eski "çapalı" öneri ile yeni "isabet kapsamalı" öneri.

Sorumlu: **Emir Mutlu** (10. haftanın örnekleyicisi; 12. hafta öncesi düzeltme).

Sorun: 10. haftadaki örnekleyici aktif isabet varken yalnızca bir "çapa" isabeti garanti ediyor,
diğer isabetlerin rastlantıyla kaplanmasını bekliyordu. İsabet sayısı arttıkça kabul oranı
çöküyor, bazı turlarda istenen 1.000 örneğe ulaşılamıyor ya da yaklaşık yönteme düşülüyordu.
Yeni yöntem (``amiral_batti/sampling.py``) isabetleri kaplayan gemi-konum atamalarını (kapsamaları)
önce sayar; ikisi de tam düzgündür, fark yalnızca hız ve güvenilirliktedir.

Deney: olasılıksal ajanın gerçek 8x8 ve 10x10 oyunlarında Monte Carlo ile karar verdiği ve aktif
isabet bulunan bütün turlarda iki örnekleyici aynı gözlemden 1.000'er örnek çeker. Kabul oranı,
süre ve istenen örnek sayısına ulaşılamayan tur sayısı aktif isabet sayısına göre raporlanır.
Eski yöntem karşılaştırma için bu betikte (``AnchoredSampler``) saklanmıştır.

Çalıştırma:  python experiments/compare_samplers.py            (~3 dk)
Çıktı:       results/sampler_comparison.md
"""

from __future__ import annotations

import argparse
import random
import sys
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amiral_batti.agents import ProbabilisticAgent  # noqa: E402
from amiral_batti.config import CONFIGS  # noqa: E402
from amiral_batti.csp import BattleshipCSP  # noqa: E402
from amiral_batti.game import GameSession  # noqa: E402
from amiral_batti.generator import DEFAULT_BASE_SEED, generate_boards  # noqa: E402
from amiral_batti.sampling import ConsistentLayoutSampler, _mask  # noqa: E402
from amiral_batti.utils import ensure_utf8_output, fmt_int  # noqa: E402

N_SAMPLES = 1000
MAX_ATTEMPTS = 200 * N_SAMPLES


class AnchoredSampler:
    """10. haftanın örnekleyicisi (yalnızca karşılaştırma için): tek çapa isabetli reddetmeli örnekleme."""

    def __init__(self, csp: BattleshipCSP, seed):
        self.rng = random.Random(seed)
        n = csp.board_size
        self.k = len(csp.variables)
        self.masks = [[_mask(p.cells, n) for p in csp.domains[var]] for var in csp.variables]
        self.hits = _mask(csp.active_hits, n)
        self.feasible = all(self.masks)
        self.anchor_idx = None
        if self.hits and self.feasible:
            best = None
            for cell in sorted(csp.active_hits):
                bit = 1 << (cell[0] * n + cell[1])
                covering = sum(1 for ms in self.masks for m in ms if m & bit)
                if best is None or covering < best[0]:
                    best = (covering, bit)
            bit = best[1]
            self.anchor_idx = [[j for j, m in enumerate(ms) if m & bit] for ms in self.masks]
            self.eligible = [i for i in range(self.k) if self.anchor_idx[i]]
            self.ratio = [len(self.anchor_idx[i]) / len(self.masks[i]) for i in range(self.k)]
            self.feasible = bool(self.eligible)
            self.max_ratio = max((self.ratio[i] for i in self.eligible), default=1.0)

    def attempt(self) -> bool:
        rng, masks = self.rng, self.masks
        if self.anchor_idx is None:
            used = 0
            for i in range(self.k):
                m = masks[i][rng.randrange(len(masks[i]))]
                if m & used:
                    return False
                used |= m
            return True
        a = self.eligible[rng.randrange(len(self.eligible))]
        if self.ratio[a] < self.max_ratio and rng.random() * self.max_ratio >= self.ratio[a]:
            return False
        idx = self.anchor_idx[a]
        used = masks[a][idx[rng.randrange(len(idx))]]
        for i in range(self.k):
            if i == a:
                continue
            m = masks[i][rng.randrange(len(masks[i]))]
            if m & used:
                return False
            used |= m
        return not self.hits & ~used

    def sample_count(self) -> tuple[int, int]:
        accepted = attempts = 0
        if self.feasible:
            while accepted < N_SAMPLES and attempts < MAX_ATTEMPTS:
                attempts += 1
                accepted += self.attempt()
        return accepted, attempts


def measure(csp: BattleshipCSP, seed) -> dict[str, tuple[int, int, float]]:
    out = {}
    t0 = time.perf_counter()
    accepted, attempts = AnchoredSampler(csp, seed).sample_count()
    out["eski"] = (accepted, attempts, (time.perf_counter() - t0) * 1000)
    t0 = time.perf_counter()
    sampler = ConsistentLayoutSampler(csp, seed=seed)
    accepted = len(sampler.sample_indices(N_SAMPLES, MAX_ATTEMPTS))
    out["yeni"] = (accepted, sampler.stats.attempts, (time.perf_counter() - t0) * 1000)
    out["kismi"] = sampler.covered_hits < len(csp.active_hits)        # kapsama sınırına ulaşıldı mı?
    return out


def main() -> int:
    ensure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--games", type=int, default=100)
    parser.add_argument("--configs", nargs="+", default=["8x8", "10x10"])
    args = parser.parse_args()

    lines = ["# Monte Carlo örnekleyicisi: eski (çapalı) ve yeni (isabet kapsamalı) öneri", "",
             "Sorumlu: Emir Mutlu. Komut: `python experiments/compare_samplers.py` · "
             f"Tarih: {datetime.now():%Y-%m-%d %H:%M}", "",
             f"Olasılıksal ajanın ana deney tahtalarındaki ilk {args.games} oyununda Monte Carlo ile karar "
             "verilen ve aktif isabet bulunan **bütün turlar**; iki örnekleyici aynı gözlemden "
             f"{fmt_int(N_SAMPLES)} örnek ister (deneme bütçesi {fmt_int(MAX_ATTEMPTS)}). İkisi de tam düzgündür; "
             "fark kabul oranı, süre ve güvenilirliktedir. *Kapsama sınırı*: kapsama sayısı 20.000'i aştığı için "
             "isabetlerin bir kısmının örnekten sonra denetlendiği tur (`amiral_batti/sampling.py`).", ""]
    for name in args.configs:
        config = CONFIGS[name]
        stats = defaultdict(lambda: {"n": 0, "acc": [0.0, 0.0], "ms": [0.0, 0.0], "short": [0, 0], "partial": 0})
        for seed, board in generate_boards(config, args.games, base_seed=DEFAULT_BASE_SEED):
            agent = ProbabilisticAgent()
            session = GameSession(agent, board, agent_seed=f"{seed}:probabilistic")
            while not session.done:
                obs = session.observation
                csp = BattleshipCSP.from_observation(obs)
                hits = len(csp.active_hits)
                if obs.num_shots and hits and csp.search_space_size() > agent.max_search_space:
                    row = stats[min(hits, 5)]
                    row["n"] += 1
                    result = measure(csp, f"{seed}:{obs.num_shots}")
                    for k, key in enumerate(("eski", "yeni")):
                        accepted, attempts, ms = result[key]
                        row["acc"][k] += accepted / attempts if attempts else 0.0
                        row["ms"][k] += ms
                        row["short"][k] += accepted < N_SAMPLES
                    row["partial"] += result["kismi"]
                session.step()
        lines += [f"## {name}", "",
                  "| Aktif isabet | Tur | Kabul oranı (eski → yeni) | Süre, ms (eski → yeni) | "
                  "1.000 örneğe ulaşılamayan tur (eski → yeni) | Kapsama sınırına ulaşılan tur (yeni) |",
                  "|---|---:|---:|---:|---:|---:|"]
        for hits in sorted(stats):
            row = stats[hits]
            n = row["n"]
            label = str(hits) if hits < 5 else "5+"
            lines.append(f"| {label} | {n} | %{100 * row['acc'][0] / n:.1f} → %{100 * row['acc'][1] / n:.1f} | "
                         f"{row['ms'][0] / n:.1f} → {row['ms'][1] / n:.1f} | {row['short'][0]} → {row['short'][1]} | "
                         f"{row['partial']} |")
        lines.append("")
        print(f"{name} tamam", file=sys.stderr)
    lines += ["**Yorum.** Eski öneride kabul oranı her yeni isabetle yaklaşık yarıya iner, çünkü çapa dışındaki "
              "isabetlerin rastlantıyla kaplanması gerekir. Yeni öneride isabetler kapsama olarak önceden "
              "yerleştirildiği için kabul oranı yalnızca serbest gemilerin çakışma oranına bağlıdır ve isabet "
              "sayısıyla düşmez; yalnızca kapsama sınırına ulaşılan nadir turlarda (son sütun) düşer. "
              "Ayrıntı: `amiral_batti/sampling.py`, `docs/03_csp_modeli.md` §6."]
    out = ROOT / "results" / "sampler_comparison.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Yazıldı: {out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
