"""Çözücünün tahta boyutuna göre süresi ve Monte Carlo ile karşılaştırması (11. hafta).

Sorumlu: **Emir Mutlu**.

Boş tahtada bütün tutarlı yerleşimleri tam sayan geri izlemeli çözücünün süresi, tahta büyüdükçe
üstel olarak artar. Aynı tahtalarda Monte Carlo örneklemenin (N = 1.000) süresi neredeyse sabittir.
Proje filosuyla 10x10'da tam sayım ölçülemeyecek kadar uzun sürdüğünden süresi, 8x8'de ölçülen sayım
hızından tahmin edilir.

Çalıştırma:  python experiments/solver_timing.py     (makine boşken çalıştırın; süre ölçer)
Çıktılar:    results/solver_timing.md, results/figures/cozucu_sure.png
"""

from __future__ import annotations

import math
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from amiral_batti.board import all_placements  # noqa: E402
from amiral_batti.csp import BacktrackingSolver, BattleshipCSP  # noqa: E402
from amiral_batti.generator import acceptance_rate  # noqa: E402
from amiral_batti.sampling import ConsistentLayoutSampler  # noqa: E402
from amiral_batti.utils import ensure_utf8_output, fmt_int  # noqa: E402

FLEETS = {
    "3, 2, 2 (6x6 filosu)": ((3, 2, 2), range(4, 11)),
    "4, 3, 3, 2 (8x8 filosu)": ((4, 3, 3, 2), range(5, 10)),
}
PROJECT_10 = (5, 4, 3, 3, 2)


def timed(fn, repeat: int = 1):
    best = math.inf
    value = None
    for _ in range(repeat):
        t0 = time.perf_counter()
        value = fn()
        best = min(best, time.perf_counter() - t0)
    return value, best


def main() -> int:
    ensure_utf8_output()
    rows = []
    for label, (lengths, sizes) in FLEETS.items():
        for n in sizes:
            csp = BattleshipCSP(n, lengths)
            count, t_count = timed(lambda: BacktrackingSolver(csp).count(), repeat=1 if n >= 8 else 3)
            if count <= 3_000_000:
                _, t_enum = timed(lambda: sum(1 for _ in BacktrackingSolver(csp).solutions()))
            else:
                t_enum = None
            _, t_mc = timed(lambda: ConsistentLayoutSampler(csp, seed=n).probability_map(1000), repeat=3)
            rows.append((label, lengths, n, count, t_count, t_enum, t_mc))
            print(f"{label} n={n}: {count:,} yerleşim, sayım {t_count:.3f} sn, MC {t_mc * 1000:.1f} ms",
                  file=sys.stderr)

    # 10x10 proje filosu: sayı Monte Carlo ile tahmin, süre 8x8 proje filosundaki sayım hızından.
    product = math.prod(len(all_placements(10, length)) for length in PROJECT_10)
    symmetry = math.prod(math.factorial(k) for k in Counter(PROJECT_10).values())
    estimate_10 = product * acceptance_rate(10, PROJECT_10, samples=200_000, seed=1) / symmetry
    speed_8 = next(count / t for (_, lengths, n, count, t, _, _) in rows if lengths == (4, 3, 3, 2) and n == 8)
    est_time_10 = estimate_10 / speed_8
    _, t_mc_10 = timed(lambda: ConsistentLayoutSampler(BattleshipCSP(10, PROJECT_10), seed=10).probability_map(1000),
                       repeat=3)

    lines = ["# Çözücü süresi ve tahta boyutu", "",
             "Sorumlu: Emir Mutlu (11. hafta). Boş tahta; 'sayım' = bütün tutarlı yerleşimlerin sayısı "
             "(`BacktrackingSolver.count`), 'listeleme' = hepsinin tek tek üretilmesi (olasılık hesabı bunu "
             "gerektirir), 'MC' = 1.000 düzgün örnekten olasılık haritası. Komut: `python experiments/solver_timing.py`",
             "", "| Filo | Tahta | Tutarlı yerleşim | Sayım (sn) | Listeleme (sn) | MC, N=1.000 (ms) |",
             "|---|---|---:|---:|---:|---:|"]
    for label, _, n, count, t_count, t_enum, t_mc in rows:
        enum_text = f"{t_enum:.3f}" if t_enum is not None else "-"
        lines.append(f"| {label} | {n}x{n} | {fmt_int(count)} | {t_count:.3f} | {enum_text} | {t_mc * 1000:.1f} |")
    lines.append(f"| 5, 4, 3, 3, 2 (10x10 filosu) | 10x10 | ≈ {fmt_int(estimate_10)} (tahmin) | "
                 f"≈ {est_time_10 / 60:.0f} dk (tahmin) | - | {t_mc_10 * 1000:.1f} |")
    lines += ["", "**Sonuç.** Tam sayımın süresi tahta büyüdükçe üstel artıyor (grafikte logaritmik eksende "
              "neredeyse düz çizgi). Monte Carlo'nun süresi ise tahta boyutundan neredeyse bağımsız: 10x10'da "
              f"1.000 örnek ~{t_mc_10 * 1000:.0f} ms. Bu yüzden ajan küçük durumlarda tam sayım, büyük durumlarda "
              "örnekleme kullanır.", ""]
    (ROOT / "results" / "solver_timing.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

    from plot_style import INK, INK_2, SURFACE, apply_style, plt
    apply_style()
    fig, ax = plt.subplots(figsize=(9, 4.8))
    colors = {"3, 2, 2 (6x6 filosu)": "#2a78d6", "4, 3, 3, 2 (8x8 filosu)": "#eb6834"}
    for label, (lengths, _) in FLEETS.items():
        data = [(n, t_count, t_mc) for (lab, _, n, _, t_count, _, t_mc) in rows if lab == label]
        ax.plot([d[0] for d in data], [d[1] for d in data], color=colors[label], linewidth=2, marker="o",
                markeredgecolor=SURFACE, label=f"Tam sayım, filo {label}")
        ax.plot([d[0] for d in data], [d[2] for d in data], color=colors[label], linewidth=1.5, linestyle="--",
                marker="s", markersize=5, markeredgecolor=SURFACE, label=f"Monte Carlo N=1.000, filo {label}")
    ax.plot([10], [est_time_10], marker="o", markersize=9, markerfacecolor=SURFACE, markeredgecolor="#1baf7a",
            markeredgewidth=2, linestyle="none", label="Tam sayım, 10x10 proje filosu (tahmin)")
    ax.plot([10], [t_mc_10], marker="s", markersize=7, color="#1baf7a", linestyle="none",
            markeredgecolor=SURFACE, label="Monte Carlo, 10x10 proje filosu")
    ax.annotate(f"≈ {est_time_10 / 60:.0f} dk", (10, est_time_10), textcoords="offset points", xytext=(-8, 6),
                ha="right", fontsize=9, color=INK_2)
    ax.set_yscale("log")
    ax.set_xlabel("Tahta boyutu (n x n)")
    ax.set_ylabel("Süre (sn, log ölçek)")
    ax.set_title("Boş tahtada tam sayım üstel büyür, Monte Carlo neredeyse sabit kalır", loc="left",
                 color=INK)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(ROOT / "results" / "figures" / "cozucu_sure.png", dpi=200)
    plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
