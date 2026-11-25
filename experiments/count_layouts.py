"""Boş tahtada kurallara uygun filo yerleşimi sayısı: neden 10x10'da tam sayım imkânsız?

* 6x6 ve 8x8: geri izlemeli CSP çözücüyle TAM sayım.
* 10x10: tam sayım pratikte imkânsız; Monte Carlo ile TAHMİN:
      sayı ~= (her geminin konum sayılarının çarpımı) x (çakışmama oranı) / (özdeş gemi sıralamaları)
  Çakışmama oranı, gemileri bağımsız rastgele yerleştirip çakışmayanların oranı ölçülerek bulunur.
  Aynı tahmin 6x6 ve 8x8'de tam sayımla karşılaştırılarak doğrulanır.
* Çözücü yöntemlerinin karşılaştırması (6x6): düz geri izleme / MRV / ileri kontrol / simetri kırma.

Çalıştırma:  python experiments/count_layouts.py
Çıktı:       results/layout_counts.md
"""

from __future__ import annotations

import math
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amiral_batti.board import all_placements  # noqa: E402
from amiral_batti.config import CONFIGS  # noqa: E402
from amiral_batti.csp import BacktrackingSolver, BattleshipCSP  # noqa: E402
from amiral_batti.generator import acceptance_rate  # noqa: E402
from amiral_batti.utils import ensure_utf8_output, fmt_int  # noqa: E402

SAMPLES = 400_000


def estimate(size: int, lengths) -> tuple[float, float, float]:
    product = math.prod(len(all_placements(size, length)) for length in lengths)
    symmetry = math.prod(math.factorial(k) for k in Counter(lengths).values())
    rate = acceptance_rate(size, lengths, samples=SAMPLES, seed=1)
    se = math.sqrt(rate * (1 - rate) / SAMPLES)
    return product * rate / symmetry, product * 1.96 * se / symmetry, rate


def main() -> int:
    ensure_utf8_output()
    lines = ["# Boş tahtada geçerli filo yerleşimi sayısı", "",
             "| Tahta | Gemiler | Konum sayıları çarpımı | Tam sayım (CSP) | Süre | Monte Carlo tahmini (±%95) | Çakışmama oranı |",
             "|---|---|---:|---:|---:|---:|---:|"]
    speed = None          # 8x8 tam sayımında ölçülen hız (yerleşim / sn)
    estimate_10 = None
    for name, config in CONFIGS.items():
        lengths = config.ship_lengths
        product = math.prod(len(all_placements(config.size, length)) for length in lengths)
        est, half, rate = estimate(config.size, lengths)
        if config.size <= 8:
            solver = BacktrackingSolver(BattleshipCSP(config.size, lengths))
            exact = solver.count()
            exact_text, time_text = f"{fmt_int(exact)}", f"{solver.stats.elapsed_ms / 1000:.2f} sn"
            speed = exact / (solver.stats.elapsed_ms / 1000)
        else:
            exact_text, time_text = "pratikte imkânsız", "-"
            estimate_10 = est
        print(f"{name}: tahmin {est:,.0f}, tam {exact_text}", file=sys.stderr)
        lines.append(f"| {name} | {', '.join(map(str, lengths))} | {fmt_int(product)} | {exact_text} | {time_text} | "
                     f"{fmt_int(est)} ± {fmt_int(half)} | {rate:.4f} |")

    lines += ["", "Notlar:",
              "- Özdeş gemilerin yer değiştirmesi aynı yerleşim sayılır (simetri kırma); örn. 6x6'daki iki 2'lik gemi.",
              f"- Monte Carlo tahmini {fmt_int(SAMPLES)} rastgele denemeyle yapılmıştır; 6x6 ve 8x8'de tam sayımla uyumu tahmini doğrular."]
    if speed and estimate_10:
        minutes = estimate_10 / speed / 60
        lines.append(
            f"- 8x8 tam sayımında ölçülen hızla (saniyede ~{speed / 1e6:.1f} milyon yerleşim) 10x10'daki "
            f"~{estimate_10 / 1e9:.0f} milyar yerleşimi yalnızca saymak bile ~{minutes:.0f} dakika sürerdi. "
            "Olasılıksal ajan bunu oyun boyunca her atışta (10x10'da onlarca kez) ve 1.000 oyun için yapmak "
            "zorunda olduğundan 10x10'da tam sayım yerine Monte Carlo örnekleme kullanılacaktır.")
    lines.append("")

    # Yöntem karşılaştırması (6x6, öneri örneği: D4 isabet, C4 ve D3 ıskalama).
    from amiral_batti.board import label_to_cell
    csp = BattleshipCSP(6, (3, 2, 2), misses=[label_to_cell("C4"), label_to_cell("D3")], hits=[label_to_cell("D4")])
    lines += ["## Çözücü yöntemlerinin karşılaştırması (6x6, D4 isabet, C4 ve D3 ıskalama)", "",
              "| Yöntem | Bulunan çözüm | Denenen düğüm | Budanan dal | Süre (ms) |", "|---|---:|---:|---:|---:|"]
    variants = [
        ("Düz geri izleme", dict(forward_checking=False, use_mrv=False, symmetry_breaking=False)),
        ("+ simetri kırma", dict(forward_checking=False, use_mrv=False)),
        ("+ ileri kontrol (forward checking)", dict(use_mrv=False)),
        ("+ MRV (tam yöntem)", dict()),
    ]
    for label, options in variants:
        solver = BacktrackingSolver(csp, **options)
        solutions = solver.solve_all()
        lines.append(f"| {label} | {fmt_int(len(solutions))} | {fmt_int(solver.stats.nodes)} | {fmt_int(solver.stats.pruned)} | "
                     f"{solver.stats.elapsed_ms:.1f} |")
    lines += ["", "Simetri kırma kapalıyken her yerleşim iki kez (iki özdeş 2'lik geminin iki sıralaması) bulunur.", ""]

    out = ROOT / "results" / "layout_counts.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
