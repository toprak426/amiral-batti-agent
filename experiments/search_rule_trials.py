"""Arama kuralı denemeleri: açgözlü "en olası hücre" kuralına iki iyileştirme adayı (12. hafta öncesi).

Sorumlu: **Emir Mutlu**.

Ana deneyde zamanın en çok son (küçük) gemiyi ararken kaybedildiği görüldü (``docs/08`` §5). Açgözlü
kural yalnızca bir sonraki atışın isabet olasılığına bakar. İki aday denendi:

1. **Küçük gemi ağırlıklı arama** (``kucuk_gemi_a<α>``): aktif isabet yokken hücre puanı
   ``Σ_L P_L(h) · L^(−α)``; ``P_L(h)``: ``h``'nin ``L`` uzunluğundaki (batmamış) bir gemiye ait olma
   olasılığı. Küçük gemilere ait olabilecek hücreler öne çıkar; α = 0 açgözlü kuralın kendisidir.
   Aktif isabet varken açgözlü kural kullanılır.
2. **İki adım ileri bakış** (``ileri_bakis``): en olası 6 aday hücre arasından sonraki iki atıştaki
   beklenen isabet sayısı en yüksek olan seçilir::

       P(h) + P(h) · max P(h' | h isabet) + (1 − P(h)) · max P(h' | h ıskalama)

   ``P(h)`` ajanın her zamanki haritasından (tam sayım ya da Monte Carlo), koşullu olasılıklar ayrıca
   çekilen 2.000 düzgün örnekten tahmin edilir. ``ileri_bakis_arama`` yalnızca aktif isabet yokken
   ileri bakar, aktif isabet varken açgözlü kuralı kullanır.

Deney: 10x10'da ana deneyden AYRI 2.000 tahta (tahta 1000–2999; ana deney 0–999'u kullanır); bütün
kurallar aynı tahtalarda oynar (eşleştirilmiş). Iskalamalar "arama" (aktif isabet yokken) ve "hedef"
(aktif isabet varken) diye ayrılır. Benimseme ölçütü: açgözlü kurala göre farkın %95 güven aralığı
sıfırı dışlamalı.

Çalıştırma:  python experiments/search_rule_trials.py               (16 çekirdekte ~27 dk)
             python experiments/search_rule_trials.py --games 100   (hızlı deneme)
Çıktı:       results/search_rule_trials.md
"""

from __future__ import annotations

import argparse
import math
import os
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amiral_batti.agents import ProbabilisticAgent  # noqa: E402
from amiral_batti.agents.probabilistic import EMPTY_BOARD_SAMPLES  # noqa: E402
from amiral_batti.board import ShotResult  # noqa: E402
from amiral_batti.config import get_config  # noqa: E402
from amiral_batti.csp import BacktrackingSolver, BattleshipCSP  # noqa: E402
from amiral_batti.game import GameSession  # noqa: E402
from amiral_batti.generator import DEFAULT_BASE_SEED, board_seed, generate_board  # noqa: E402
from amiral_batti.sampling import ConsistentLayoutSampler  # noqa: E402
from amiral_batti.utils import ensure_utf8_output, fmt_int  # noqa: E402

LOOKAHEAD_SAMPLES = 2000
"""İleri bakışta koşullu olasılıkların tahmin edildiği örnek sayısı."""

CANDIDATES = 6
"""İleri bakışta değerlendirilen aday hücre sayısı (haritadaki en olası hücreler)."""


def _count_by_length(layouts, n: int, limit: int | None = None):
    """Yerleşimlerden gemi uzunluğuna göre hücre sayımları: ``({L: n×n sayım}, toplam)``.

    ``limit`` aşılırsa None (tam sayım çok büyük, Monte Carlo'ya geçilir)."""
    grids: dict[int, list[list[int]]] = {}
    total = 0
    for layout in layouts:
        total += 1
        if limit is not None and total > limit:
            return None
        for placement in layout:
            grid = grids.get(placement.length)
            if grid is None:
                grid = grids[placement.length] = [[0] * n for _ in range(n)]
            for row, col in placement.cells:
                grid[row][col] += 1
    return (grids, total) if total else None


class SmallShipAgent(ProbabilisticAgent):
    """Aktif isabet yokken puan ``Σ_L P_L(h) · L^(−α)``; aktif isabet varken açgözlü kural."""

    _empty_cache: dict[tuple, tuple] = {}

    def __init__(self, seed=None, alpha: float = 1.0, name: str | None = None, **kwargs):
        super().__init__(seed, name=name, **kwargs)
        self.alpha = alpha

    def select_shot(self, observation):
        if observation.active_hits or len(set(observation.remaining_ship_lengths)) <= 1:
            return super().select_shot(observation)
        maps = self._length_maps(observation)
        if maps is None:
            return super().select_shot(observation)
        grids, _ = maps
        shot = observation.shot_cells
        n = observation.size
        weights = {length: length ** -self.alpha for length in grids}
        scores = {(r, c): sum(grid[r][c] * weights[length] for length, grid in grids.items())
                  for r in range(n) for c in range(n) if (r, c) not in shot}
        top = max(scores.values())
        return self.rng.choice([cell for cell, score in scores.items() if score >= top - 1e-9])

    def _length_maps(self, observation):
        """Ajanın kendi yöntem seçimiyle (tam sayım / Monte Carlo) uzunluğa göre sayımlar."""
        if observation.num_shots == 0:
            key = (observation.size, observation.ship_lengths)
            if key not in self._empty_cache:
                rng = random.Random(f"bos-tahta:{observation.size}:{observation.ship_lengths}")
                self._empty_cache[key] = self._count(observation, rng, max(EMPTY_BOARD_SAMPLES, self.n_samples))
            return self._empty_cache[key]
        return self._count(observation, self.rng, self.n_samples)

    def _count(self, observation, rng, n_samples):
        csp = BattleshipCSP.from_observation(observation)
        if csp.search_space_size() <= self.max_search_space:
            exact = _count_by_length(BacktrackingSolver(csp).solutions(), csp.board_size, self.max_solutions)
            if exact is not None:
                return exact
        samples = ConsistentLayoutSampler(csp, rng=rng).sample(n_samples)
        return _count_by_length(samples, csp.board_size) if len(samples) >= self.min_samples else None


def _cell_bitsets(layouts, n: int) -> list[int]:
    """Her hücre için örnekler üzerinde bit kümesi: ``s``. bit, ``s``. örnekte hücrede gemi var demek."""
    nbytes = (len(layouts) + 7) // 8
    arrays = [bytearray(nbytes) for _ in range(n * n)]
    for s, layout in enumerate(layouts):
        byte, bit = s >> 3, 1 << (s & 7)
        for placement in layout:
            for row, col in placement.cells:
                arrays[row * n + col][byte] |= bit
    return [int.from_bytes(a, "little") for a in arrays]


class LookaheadAgent(ProbabilisticAgent):
    """En olası ``CANDIDATES`` hücre arasından sonraki iki atışta beklenen isabeti en çok olanı seçer."""

    def __init__(self, seed=None, hunt_only: bool = False, name: str | None = None, **kwargs):
        super().__init__(seed, name=name, **kwargs)
        self.hunt_only = hunt_only

    def select_shot(self, observation):
        if self.hunt_only and observation.active_hits:
            return super().select_shot(observation)
        method, pmap = self.compute_map(observation)
        self.last_map, self.last_method = pmap, method
        self.method_counts[method] += 1
        shot = observation.shot_cells
        n = observation.size
        unshot = [(r, c) for r in range(n) for c in range(n) if (r, c) not in shot]
        csp = BattleshipCSP.from_observation(observation)
        layouts = ConsistentLayoutSampler(csp, rng=self.rng).sample(LOOKAHEAD_SAMPLES)
        if len(layouts) < 50 or len(unshot) < 2:
            return self.rng.choice(pmap.most_likely_cells(exclude=shot))
        bits = _cell_bitsets(layouts, n)
        total = len(layouts)
        ones = [b.bit_count() for b in bits]
        others = [r * n + c for r, c in unshot]
        candidates = sorted(unshot, key=lambda cell: -pmap.counts[cell[0]][cell[1]])[:CANDIDATES]
        scores = {}
        for cell in candidates:
            index = cell[0] * n + cell[1]
            p = pmap.probability(cell)
            mine, hits = bits[index], ones[index]
            after_hit = after_miss = 0.0
            if hits:
                after_hit = max((mine & bits[j]).bit_count() for j in others if j != index) / hits
            if total - hits:
                after_miss = max(ones[j] - (mine & bits[j]).bit_count() for j in others if j != index) / (total - hits)
            scores[cell] = p + p * after_hit + (1 - p) * after_miss
        top = max(scores.values())
        return self.rng.choice([cell for cell, score in scores.items() if score >= top - 1e-12])


RULES = {
    "probabilistic": ("Açgözlü (ana yöntem)", lambda: ProbabilisticAgent()),
    "kucuk_gemi_a0.5": ("Küçük gemi ağırlıklı, α = 0,5", lambda: SmallShipAgent(alpha=0.5, name="kucuk_gemi_a0.5")),
    "kucuk_gemi_a1": ("Küçük gemi ağırlıklı, α = 1", lambda: SmallShipAgent(alpha=1.0, name="kucuk_gemi_a1")),
    "kucuk_gemi_a2": ("Küçük gemi ağırlıklı, α = 2", lambda: SmallShipAgent(alpha=2.0, name="kucuk_gemi_a2")),
    "ileri_bakis": ("İki adım ileri bakış (her tur)", lambda: LookaheadAgent(name="ileri_bakis")),
    "ileri_bakis_arama": ("İki adım ileri bakış (yalnızca arama)",
                          lambda: LookaheadAgent(hunt_only=True, name="ileri_bakis_arama")),
}
REFERENCE = "probabilistic"


def play_chunk(args):
    """Bir kuralın bir tahta dilimindeki oyunları: (tahta, atış, arama ıskalaması, hedef ıskalaması, ms)."""
    rule, config_name, start, count, base_seed = args
    config = get_config(config_name)
    agent = RULES[rule][1]()
    rows = []
    for index in range(start, start + count):
        seed = board_seed(base_seed, config, index)
        session = GameSession(agent, generate_board(config, seed=seed), agent_seed=f"{seed}:{agent.name}")
        hunt = target = 0
        while not session.done:
            active = bool(session.observation.active_hits)
            if session.step().result is ShotResult.MISS:
                target += active
                hunt += not active
        result = session.result()
        rows.append((index, result.shots, hunt, target, result.total_time_ms))
    return rule, rows


def tr(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def main() -> int:
    ensure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default="10x10")
    parser.add_argument("--games", type=int, default=2000)
    parser.add_argument("--start", type=int, default=1000, help="ilk tahta (ana deney 0–999'u kullanır)")
    parser.add_argument("--seed", type=int, default=DEFAULT_BASE_SEED)
    parser.add_argument("--workers", type=int, default=None)
    args = parser.parse_args()

    workers = args.workers or max(1, (os.cpu_count() or 2) - 1)
    chunk = max(1, math.ceil(args.games / (workers * 4)))
    jobs = [(rule, args.config, s, min(chunk, args.start + args.games - s), args.seed)
            for rule in RULES for s in range(args.start, args.start + args.games, chunk)]
    results: dict[str, list] = {rule: [] for rule in RULES}
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for done, future in enumerate(as_completed([pool.submit(play_chunk, job) for job in jobs]), start=1):
            rule, rows = future.result()
            results[rule].extend(rows)
            if done % max(1, len(jobs) // 10) == 0:
                print(f"  {done}/{len(jobs)} parça ({time.perf_counter() - t0:.0f} sn)", file=sys.stderr)
    elapsed = time.perf_counter() - t0
    for rows in results.values():
        rows.sort()

    reference = {row[0]: row[1] for row in results[REFERENCE]}
    lines = ["# Arama kuralı denemeleri: açgözlü kurala iki iyileştirme adayı", "",
             f"Sorumlu: Emir Mutlu. Komut: `python experiments/search_rule_trials.py --games {args.games}` · "
             f"Tarih: {datetime.now():%Y-%m-%d %H:%M} · Süre: {elapsed / 60:.1f} dk", "",
             f"{args.config}, ana deneyden ayrı **{fmt_int(args.games)} tahta** (tahta {args.start}–"
             f"{args.start + args.games - 1}, taban tohum {args.seed}); bütün kurallar aynı tahtalarda. "
             "**Fark** = kural − açgözlü kural (negatif: daha az atış); %95 güven aralığı eşleştirilmiş "
             "farklardan. Iskalamalar: *arama* = aktif isabet yokken, *hedef* = aktif isabet varken. "
             "Kuralların tanımı: `experiments/search_rule_trials.py`.", "",
             "| Kural | Ortalama atış (medyan) | Arama ıskalaması | Hedef ıskalaması | "
             "Fark ± %95 GA | Anlamlı mı? | ms/atış |",
             "|---|---:|---:|---:|---:|---|---:|"]
    for rule, (label, _) in RULES.items():
        rows = results[rule]
        shots = [row[1] for row in rows]
        diffs = [row[1] - reference[row[0]] for row in rows]
        mean_diff = statistics.fmean(diffs)
        half = 1.96 * statistics.stdev(diffs) / math.sqrt(len(diffs)) if any(diffs) else 0.0
        if rule == REFERENCE:
            diff_text, significant = "–", "–"
        else:
            diff_text = f"{'+' if mean_diff >= 0 else '−'}{tr(abs(mean_diff))} ± {tr(half)}"
            significant = "evet" if abs(mean_diff) > half else "hayır"
        ms = sum(row[4] for row in rows) / sum(shots)
        median = f"{statistics.median(shots):g}".replace(".", ",")
        lines.append(f"| {label} | {tr(statistics.fmean(shots))} ({median}) | "
                     f"{tr(statistics.fmean(row[2] for row in rows))} | {tr(statistics.fmean(row[3] for row in rows))} | "
                     f"{diff_text} | {significant} | {tr(ms, 1)} |")
    lines += ["", f"*ms/atış {workers} paralel işçiyle ölçüldü; tek süreç ölçümünden yüksektir.*"]
    out = ROOT / "results" / "search_rule_trials.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Yazıldı: {out} ({elapsed / 60:.1f} dk)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
