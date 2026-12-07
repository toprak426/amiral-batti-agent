"""Tam sayım ile Monte Carlo örneklemenin karşılaştırılması (10.–11. hafta).

Sorumlu: **Emir Mutlu**.

1. **Düzgünlük testi:** 3x3 tahtada (gemiler 3, 2) 36 tutarlı yerleşimin her biri eşit sıklıkta
   örnekleniyor mu? Ki-kare istatistiği 35 serbestlik derecesinin kritik değeriyle karşılaştırılır.
2. **6x6'da doğruluk:** gerçek oyunlardan alınan konumlarda (oyunun başı, ortası, sonu; isabetli ve
   isabetsiz) Monte Carlo olasılıkları tam sayımla karşılaştırılır: en büyük ve ortalama mutlak hata,
   ajanın aynı kararı (en olası hücre) verme oranı ve süre, farklı örnek sayıları N için.

Çalıştırma:  python experiments/compare_exact_vs_sampling.py
Çıktılar:    results/sampling_vs_exact.md, results/figures/ornekleme_vs_tam.png
"""

from __future__ import annotations

import math
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from amiral_batti.agents import make_agent  # noqa: E402
from amiral_batti.config import CONFIG_6X6  # noqa: E402
from amiral_batti.csp import BacktrackingSolver, BattleshipCSP  # noqa: E402
from amiral_batti.game import GameSession  # noqa: E402
from amiral_batti.generator import generate_boards  # noqa: E402
from amiral_batti.probability import cell_probabilities  # noqa: E402
from amiral_batti.sampling import ConsistentLayoutSampler  # noqa: E402
from amiral_batti.utils import ensure_utf8_output, fmt_int  # noqa: E402

SAMPLE_SIZES = (30, 100, 300, 1000, 3000, 10000)
CHI2_CRITICAL_35 = 49.80          # ki-kare, 35 sd, alfa = 0,05


def uniformity_check(samples: int = 36_000) -> tuple[int, int, float]:
    sampler = ConsistentLayoutSampler(BattleshipCSP(3, (3, 2)), seed="duzgunluk")
    counts = Counter(frozenset(s) for s in sampler.sample(samples))
    expected = samples / 36
    chi2 = sum((v - expected) ** 2 / expected for v in counts.values())
    return min(counts.values()), max(counts.values()), chi2


def collect_positions(games: int = 40, checkpoints=(0, 3, 6, 9, 12, 15)):
    """Olasılıksal ajanın gerçek 6x6 oyunlarından konumlar (gözlem kopyaları)."""
    positions = []
    for seed, board in generate_boards(CONFIG_6X6, games, base_seed=99):
        session = GameSession(make_agent("probabilistic"), board, agent_seed=seed)
        while not session.done:
            if session.shots in checkpoints:
                positions.append(session.observation.copy())
            session.step()
    return positions


def main() -> int:
    ensure_utf8_output()
    lo, hi, chi2 = uniformity_check()
    positions = collect_positions()
    with_hits = sum(1 for obs in positions if obs.active_hits)

    errors = {n: [] for n in SAMPLE_SIZES}
    mean_errors = {n: [] for n in SAMPLE_SIZES}
    agree = {n: 0 for n in SAMPLE_SIZES}
    loss = {n: [] for n in SAMPLE_SIZES}
    times = {n: [] for n in SAMPLE_SIZES}
    exact_times = []
    for i, obs in enumerate(positions):
        csp = BattleshipCSP.from_observation(obs)
        t0 = time.perf_counter()
        exact = cell_probabilities(BacktrackingSolver(csp).solutions(), obs.size)
        exact_times.append((time.perf_counter() - t0) * 1000)
        open_cells = [(r, c) for r in range(6) for c in range(6) if not obs.is_shot((r, c))]
        best = set(exact.most_likely_cells(exclude=obs.shot_cells))
        for n in SAMPLE_SIZES:
            t0 = time.perf_counter()
            estimate = ConsistentLayoutSampler(csp, seed=f"karsilastirma:{i}:{n}").probability_map(n)
            times[n].append((time.perf_counter() - t0) * 1000)
            diffs = [abs(exact.probability(c) - estimate.probability(c)) for c in open_cells]
            errors[n].append(max(diffs))
            mean_errors[n].append(statistics.fmean(diffs))
            choice = estimate.most_likely_cells(exclude=obs.shot_cells)[0]
            agree[n] += choice in best
            # Karar kalitesi: seçilen hücrenin GERÇEK (tam) olasılığı en iyiden ne kadar düşük?
            loss[n].append(exact.probability(next(iter(best))) - exact.probability(choice))

    count = len(positions)
    lines = [
        "# Tam sayım ve Monte Carlo örnekleme karşılaştırması (6x6)", "",
        "Sorumlu: Emir Mutlu (10.–11. hafta). Komut: `python experiments/compare_exact_vs_sampling.py`", "",
        "## 1. Düzgünlük testi", "",
        f"3x3 tahta, gemiler (3, 2): 36 tutarlı yerleşim, 36.000 örnek (beklenen her biri 1.000). "
        f"Gözlenen en az {fmt_int(lo)}, en çok {fmt_int(hi)}; ki-kare = {chi2:.1f} "
        f"(35 sd, %5 kritik değer {CHI2_CRITICAL_35}). "
        + ("**Düzgün dağılım reddedilmiyor.**" if chi2 < CHI2_CRITICAL_35 else "**Düzgünlük reddedildi!**"),
        "", "## 2. 6x6'da doğruluk", "",
        f"Olasılıksal ajanın 40 gerçek oyunundan {count} konum (0., 3., 6., 9., 12. ve 15. atışlardan sonra); "
        f"bunların {with_hits}'inde aktif isabet var. Hata yalnızca ateş edilmemiş hücrelerde ölçüldü. "
        f"Tam sayım konum başına ortalama {statistics.fmean(exact_times):.0f} ms sürdü.", "",
        "| N | Ortalama en büyük hata | Ortalama mutlak hata | Teorik std. hata (p=0,5) | Aynı karar | "
        "Olasılık kaybı | ms/konum |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for n in SAMPLE_SIZES:
        lines.append(f"| {fmt_int(n)} | {statistics.fmean(errors[n]):.3f} | {statistics.fmean(mean_errors[n]):.4f} | "
                     f"{0.5 / math.sqrt(n):.3f} | %{100 * agree[n] / count:.1f} | {statistics.fmean(loss[n]):.4f} | "
                     f"{statistics.fmean(times[n]):.1f} |")
    lines += ["",
              "- **Aynı karar:** Monte Carlo'nun seçtiği hücre, tam sayımın en olası hücrelerinden biri mi (eşitlikler "
              "dahil)? Seçim farklı olduğunda bunun nedeni, olasılıkları birbirine çok yakın hücrelerin sırasının "
              "örnekleme gürültüsüyle yer değiştirmesidir.",
              "- **Olasılık kaybı:** seçilen hücrenin gerçek (tam sayım) olasılığının, en iyi hücrenin olasılığından "
              "ortalama ne kadar düşük olduğu. Karar farklı olsa bile seçilen hücre en iyiye çok yakındır; bu yüzden "
              "atış sayısı örnek sayısından neredeyse etkilenmez (`results/sample_size_summary.md`).",
              "- Hata N ile yaklaşık 1/√N hızında düşer (örnek sayısı 100 kat → hata 10 kat).", ""]
    out = ROOT / "results" / "sampling_vs_exact.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

    from plot_style import INK, SURFACE, apply_style, plt
    apply_style()
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.3))
    ns = list(SAMPLE_SIZES)
    axes[0].plot(ns, [statistics.fmean(errors[n]) for n in ns], color="#2a78d6", linewidth=2, marker="o",
                 markeredgecolor=SURFACE, label="En büyük hata (ortalama)")
    axes[0].plot(ns, [statistics.fmean(mean_errors[n]) for n in ns], color="#eb6834", linewidth=2, marker="o",
                 markeredgecolor=SURFACE, label="Ortalama mutlak hata")
    axes[0].plot(ns, [0.5 / math.sqrt(n) for n in ns], color="#898781", linewidth=1.2, linestyle="--",
                 label="0,5/√N (teorik, p = 0,5)")
    axes[0].set_xscale("log")
    axes[0].set_yscale("log")
    axes[0].set_xlabel("Örnek sayısı N (log)")
    axes[0].set_ylabel("Tam sayıma göre hata (log)")
    axes[0].set_title("Hata ≈ 1/√N hızında düşüyor", loc="left")
    axes[0].legend(fontsize=9)
    axes[1].plot(ns, [100 * agree[n] / count for n in ns], color="#2a78d6", linewidth=2, marker="o",
                 markeredgecolor=SURFACE)
    axes[1].set_xscale("log")
    axes[1].set_ylim(0, 100)
    axes[1].set_xlabel("Örnek sayısı N (log)")
    axes[1].set_ylabel("Tam sayımla aynı karar (%)")
    axes[1].set_title("Karar uyumu", loc="left")
    fig.suptitle(f"6x6: Monte Carlo ile tam sayımın karşılaştırması ({count} konum)", x=0.01, ha="left",
                 fontsize=11, color=INK, fontweight="semibold")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(ROOT / "results" / "figures" / "ornekleme_vs_tam.png", dpi=200)
    plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
