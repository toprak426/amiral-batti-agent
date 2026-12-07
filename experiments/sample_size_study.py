"""Örnek sayısının atış sayısına ve karar süresine etkisi (11. hafta).

Sorumlu: **Furkan Aydın**.

Olasılıksal ajan 8x8 ve 10x10'da Monte Carlo örneklemeyle karar verir. Örnek sayısı N arttıkça
olasılık tahmini iyileşir (hata ≈ 1/√N) ama karar süresi uzar. Bu deney aynı tahtalarda farklı N
değerleriyle oynatıp doğruluk–hız dengesini ölçer ve varsayılan N'yi seçer.

Çalıştırma:   python experiments/sample_size_study.py              (varsayılan: 300 oyun)
              python experiments/sample_size_study.py --games 50   (hızlı deneme)
Çıktılar:     results/sample_size_games.csv, results/sample_size_summary.md,
              results/figures/ornek_sayisi.png
"""

from __future__ import annotations

import argparse
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from amiral_batti.config import CONFIGS  # noqa: E402
from amiral_batti.experiment import (load_game_rows, run_experiment_parallel, save_rows_csv,  # noqa: E402
                                     summarize)
from amiral_batti.generator import DEFAULT_BASE_SEED  # noqa: E402
from amiral_batti.utils import ensure_utf8_output  # noqa: E402

SAMPLE_SIZES = (25, 50, 100, 250, 500, 1000, 2000)
CONFIG_NAMES = ("8x8", "10x10")


def spec(n: int):
    return (f"N={n}", "probabilistic", {"n_samples": n})


TARGET_STD_ERROR = 0.016
"""Olasılık tahmininde kabul edilen en kötü durum standart hatası (p = 0,5'te 0,5/√N)."""


def paired_difference(rows, config: str, n: int, reference: int) -> tuple[float, float]:
    """Aynı tahtalarda (N − referans) atış farkının ortalaması ve %95 güven aralığı yarı genişliği."""
    by_game: dict[int, dict[int, int]] = {}
    for r in rows:
        if r.config == config:
            by_game.setdefault(r.game, {})[int(r.agent.split("=")[1])] = r.shots
    diffs = [g[n] - g[reference] for g in by_game.values() if n in g and reference in g]
    if len(diffs) < 2:
        return 0.0, 0.0
    return statistics.fmean(diffs), 1.96 * statistics.stdev(diffs) / len(diffs) ** 0.5


def choose(rows, config: str, sizes) -> tuple[int, dict[int, tuple[float, float]]]:
    """Seçim kuralı.

    1. Her N, en büyük N ile AYNI tahtalarda karşılaştırılır (eşleştirilmiş fark ve %95 GA).
       Farkın güven aralığının tamamı sıfırın üstündeyse o N anlamlı biçimde daha kötüdür.
    2. Anlamlı biçimde kötü olmayan N'ler arasından, olasılık tahmininin en kötü durum standart
       hatası 0,5/√N ≤ ``TARGET_STD_ERROR`` olan en küçüğü seçilir (harita da doğru olsun diye;
       ısı haritası ve oracle ile karşılaştırma olasılıkların kendisini kullanır).
    """
    reference = max(sizes)
    diffs = {n: paired_difference(rows, config, n, reference) for n in sizes}
    for n in sorted(sizes):
        mean, half = diffs[n]
        if mean - half <= 0 and 0.5 / n ** 0.5 <= TARGET_STD_ERROR:
            return n, diffs
    return reference, diffs


def plot(rows, out: Path) -> None:
    from plot_style import INK, INK_2, MUTED, SURFACE, apply_style, plt

    apply_style()
    colors = {"8x8": "#2a78d6", "10x10": "#eb6834"}
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.4))
    summary = summarize(rows)
    for config in CONFIG_NAMES:
        data = sorted(((int(s.agent.split("=")[1]), s) for s in summary if s.config == config))
        xs = [n for n, _ in data]
        axes[0].errorbar(xs, [s.mean for _, s in data], yerr=[s.ci95 for _, s in data], color=colors[config],
                         linewidth=2, marker="o", markersize=6, capsize=3, label=config,
                         markeredgecolor=SURFACE)
        axes[1].plot(xs, [s.mean_ms_per_shot for _, s in data], color=colors[config], linewidth=2,
                     marker="o", markersize=6, label=config, markeredgecolor=SURFACE)
    for ax in axes:
        ax.set_xscale("log")
        ax.set_xticks(SAMPLE_SIZES)
        ax.set_xticklabels([str(n) for n in SAMPLE_SIZES])
        ax.set_xlabel("Örnek sayısı N (log ölçek)")
        ax.legend(loc="best", fontsize=9)
    axes[0].set_ylabel("Ortalama atış (± %95 GA)")
    axes[0].set_title("Atış sayısı: N'den neredeyse bağımsız (farklar GA içinde)", loc="left")
    axes[1].set_ylabel("Atış başına karar süresi (ms)")
    axes[1].set_title("Karar süresi: N ile yavaş artar (çoğu tam sayımdan)", loc="left")
    fig.suptitle("Olasılıksal ajan: Monte Carlo örnek sayısının etkisi (aynı 300 tahta; süreler 14 paralel süreçte)",
                 x=0.01, ha="left", fontsize=11, color=INK, fontweight="semibold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200)
    plt.close(fig)
    del INK_2, MUTED


def main() -> int:
    ensure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--games", type=int, default=300)
    parser.add_argument("--seed", type=int, default=DEFAULT_BASE_SEED)
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--plot-only", action="store_true", help="CSV'den yalnızca grafik ve özet üret")
    args = parser.parse_args()

    out = ROOT / "results"
    csv_path = out / "sample_size_games.csv"
    start = time.perf_counter()
    if args.plot_only:
        rows = load_game_rows(csv_path)
    else:
        rows = []
        specs = [spec(n) for n in SAMPLE_SIZES]
        for name in CONFIG_NAMES:
            print(f"{name}: {args.games} oyun x {len(specs)} örnek sayısı", file=sys.stderr)
            rows += run_experiment_parallel(CONFIGS[name], specs, n_games=args.games, base_seed=args.seed,
                                            workers=args.workers, progress=True)
        save_rows_csv(rows, csv_path)
    elapsed = time.perf_counter() - start

    summary = summarize(rows)
    lines = ["# Örnek sayısının etkisi (Monte Carlo, olasılıksal ajan)", "",
             f"- Oyun sayısı: her (tahta, N) için {len(rows) // (len(SAMPLE_SIZES) * len(CONFIG_NAMES))}, "
             f"bütün N değerleri aynı tahtalarda; taban tohum {args.seed}",
             f"- Süre: {elapsed:.0f} sn (paralel)" if not args.plot_only else "- (CSV'den yeniden üretildi)",
             "- Komut: `python experiments/sample_size_study.py`", ""]
    chosen = {}
    reference = max(SAMPLE_SIZES)
    significant_cases = []
    for config in CONFIG_NAMES:
        by_n = {int(s.agent.split("=")[1]): s for s in summary if s.config == config}
        chosen[config], diffs = choose(rows, config, SAMPLE_SIZES)
        lines += [f"## {config}", "",
                  f"| N | Ortalama atış ± %95 GA | Medyan | Fark (N − {reference}), aynı tahtalar | "
                  "Std. hata 0,5/√N | ms/atış |",
                  "|---:|---:|---:|---:|---:|---:|"]
        for n in sorted(by_n):
            s = by_n[n]
            mean, half = diffs[n]
            significant = n != reference and mean - half > 0
            if significant:
                significant_cases.append(f"{config} N={n} ({mean:+.2f} ± {half:.2f})")
            mark = " ← seçilen" if n == chosen[config] else ""
            diff_text = "–" if n == reference else f"{mean:+.2f} ± {half:.2f}" + (" (anlamlı)" if significant else "")
            lines.append(f"| {n} | {s.mean:.2f} ± {s.ci95:.2f} | {s.median:g} | {diff_text} | "
                         f"{0.5 / n ** 0.5:.3f} | {s.mean_ms_per_shot:.1f}{mark} |")
        lines.append("")
    pick = max(chosen.values())
    comparisons = len(CONFIG_NAMES) * (len(SAMPLE_SIZES) - 1)
    if not significant_cases:
        effect = ("- **Atış sayısı örnek sayısından neredeyse etkilenmiyor:** aynı tahtalarda N=25 ile N=2.000 "
                  "arasındaki farkların hepsi güven aralıklarının içinde.")
    else:
        effect = ("- **Atış sayısı örnek sayısından neredeyse etkilenmiyor.** Sınırda anlamlı çıkan: "
                  + ", ".join(significant_cases) + ". Ama daha küçük N'lerde fark anlamlı değil; yani N küçüldükçe "
                  f"düzenli bir kötüleşme yok. {comparisons} karşılaştırmada %5 düzeyinde bir tanesinin şansla "
                  "anlamlı çıkması beklenir (çoklu karşılaştırma).")
    lines += ["## Bulgular ve seçim", "",
              effect,
              "- Atış sayısının N'ye bu kadar az duyarlı olmasının nedenleri: (1) boş tahtanın haritası her zaman "
              "50.000 örnekle hesaplanır; (2) bir isabetten sonra "
              "örnekler isabetin çevresinde toplanır ve en olası komşu az örnekle de doğru seçilir; (3) oyunun "
              "sonuna doğru yerleşim sayısı azalınca ajan tam sayıma geçer, bu kısım N'den bağımsızdır.",
              "- **Karar süresi de N ile çok az artıyor:** sürenin büyük kısmı oyun sonundaki tam sayımdan ve "
              "CSP'nin kurulmasından geliyor. (Süreler 14 paralel süreçte ölçüldüğü için tek başına "
              "çalıştırmadakinden yüksektir.)",
              f"- **Seçim kuralı:** en büyük N ile aynı tahtalarda anlamlı biçimde kötü olmayan ve olasılık "
              f"tahmininin en kötü durum standart hatası 0,5/√N ≤ {TARGET_STD_ERROR} olan en küçük N. "
              f"8x8: N={chosen['8x8']}, 10x10: N={chosen['10x10']}. Ajanın varsayılanı **N={pick}** "
              "(`amiral_batti/agents/probabilistic.py`, `DEFAULT_SAMPLES`). Doğruluk ölçütü, ısı haritasının ve "
              "olasılıkların kendisinin de güvenilir olması içindir; yalnızca atış sayısına bakılsaydı N=25 de yeterdi.",
              ""]
    (out / "sample_size_summary.md").write_text("\n".join(lines), encoding="utf-8")
    plot(rows, out / "figures" / "ornek_sayisi.png")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
