"""Ek deney: gemileri olasılıksal ajanın zor bulacağı yerlere koyan "zor rakip" (12. hafta).

Proje önerisindeki ek deney ("zaman kalırsa"): Go projesinde ajanların birbirine karşı oynatılmasına
benzer şekilde, gemileri olasılıksal ajanın zor bulacağı yerlere yerleştiren bir rakip denenir.

Zor rakip (``amiral_batti/generator.py``, ``adversarial_placements``): her tahta için 100 düzgün aday
yerleşim çeker ve gemi hücrelerinin **boş tahta olasılıkları toplamı en düşük** olanı seçer. Yani
olasılıksal ajanın önselini (her geçerli yerleşim eşit olası) bilir ve gemileri ajanın en son
arayacağı hücrelere, kenarlara ve köşelere kaydırır. Tahtalar kurallara uygundur ama artık düzgün
dağılımlı değildir; ajanın temel varsayımı bilerek bozulur.

Sorular:
1. Olasılıksal ajan zor rakibe karşı ne kadar kötüleşiyor? Baseline'lar ne kadar?
2. Zor rakip tahtalarında olasılıksal ajan en güçlü baseline'ı hâlâ geçiyor mu?
3. Zor rakip tahtaları hata analizindeki "kenar gemileri" bulgusuyla tutarlı mı?

Tasarım: her tahta boyutunda 1.000 zor rakip tahtası (tohumlar ana deneyle aynı: ``2026:10x10:i``;
aynı tohumdan 100 aday çekilir). Bütün ajanlar aynı zor tahtalarda oynar (eşleştirilmiş). Düzgün
tahtalardaki değerler ana deneyden (``results/main_games.csv``) ve DataGenetics karşılaştırmasından
(``results/datagenetics_games.csv``, ilk 1.000 tahta) okunur.

Çalıştırma:  python experiments/adversarial_experiment.py                (4 çekirdekte ~15 dk)
             python experiments/adversarial_experiment.py --games 100    (hızlı deneme)
             python experiments/adversarial_experiment.py --report-only  (oyunları CSV'den okur)
Çıktılar:    results/adversarial_summary.md      özet ve karşılaştırmalar
             results/adversarial_games.csv       her oyun
             results/figures/zor_rakip.png       düzgün ve zor rakip tahtalarında ortalama atış
"""

from __future__ import annotations

import argparse
import math
import os
import random
import statistics
import sys
import time
from dataclasses import replace
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from analyze_hard_boards import features  # noqa: E402
from plot_style import AGENT_COLORS, INK_2, SURFACE, apply_style, plt  # noqa: E402

from amiral_batti.agents import AGENT_DESCRIPTIONS  # noqa: E402
from amiral_batti.board import Board  # noqa: E402
from amiral_batti.config import CONFIGS  # noqa: E402
from amiral_batti.experiment import (load_game_rows, paired_comparison, run_experiment_parallel,  # noqa: E402
                                     save_rows_csv, shots_by, summarize, summary_markdown)
from amiral_batti.generator import (ADVERSARIAL_CANDIDATES, DEFAULT_BASE_SEED, board_seed,  # noqa: E402
                                    empty_board_probabilities, placement_score)
from amiral_batti.generator import adversarial_placements, random_placements  # noqa: E402
from amiral_batti.utils import ensure_utf8_output, fmt_int  # noqa: E402

AGENTS = ("random", "hunt_target_plus", "probabilistic", "datagenetics")
MAIN, BEST_BASELINE = "probabilistic", "hunt_target_plus"
CONFIG_NAMES = ("6x6", "8x8", "10x10")
SUFFIX = "_adversarial"
SHORT_LABELS = {"random": "Rastgele", "hunt_target_plus": "En güçlü baseline\n(HT + dama + batan)",
                "probabilistic": "Olasılıksal\najan (CSP)", "datagenetics": "DataGenetics\nyoğunluğu"}


def tr(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def med(values) -> str:
    return f"{statistics.median(values):g}".replace(".", ",")


def signed(value: float, digits: int = 2) -> str:
    return ("+" if value >= 0 else "−") + tr(abs(value), digits)


def mean_ci(values) -> tuple[float, float]:
    return statistics.fmean(values), 1.96 * statistics.stdev(values) / math.sqrt(len(values))


def uniform_shots(config_name: str, agent: str, games: int) -> list[int]:
    """Düzgün tahtalardaki atışlar (ana deney ya da DataGenetics karşılaştırması, aynı tohumlar)."""
    source = "datagenetics_games.csv" if agent == "datagenetics" else "main_games.csv"
    rows = [r for r in load_game_rows(ROOT / "results" / source)
            if r.config == config_name and r.agent == agent and r.game < games]
    rows.sort(key=lambda r: r.game)
    return [r.shots for r in rows]


def board_stats(config_name: str, games: int, base_seed: int) -> dict[str, dict[str, float]]:
    """Düzgün ve zor rakip tahtalarının özellikleri (kenar gemileri, bitişiklik, boş tahta olasılığı)."""
    config = CONFIGS[config_name]
    grid = empty_board_probabilities(config.size, config.ship_lengths)
    out = {}
    for name, place in (("uniform", random_placements), ("adversarial", adversarial_placements)):
        feats, scores = [], []
        for index in range(games):
            placements = place(config.size, config.ship_lengths, random.Random(board_seed(base_seed, config, index)))
            feats.append(features(Board(config.size, placements)))
            scores.append(placement_score(placements, grid) / config.total_ship_cells)
        out[name] = {key: statistics.fmean(f[key] for f in feats) for key in feats[0]}
        out[name]["mean_p"] = statistics.fmean(scores)
    return out


def plot(results: dict, out: Path) -> None:
    apply_style()
    fig, axes = plt.subplots(1, len(CONFIG_NAMES), figsize=(13, 4.3))
    for ax, config_name in zip(axes, CONFIG_NAMES):
        n = len(AGENTS)
        for i, agent in enumerate(AGENTS):
            (mu, cu), (ma, ca) = results[config_name][agent]
            color = AGENT_COLORS[agent]
            ax.bar(i - 0.19, mu, width=0.36, color=color, alpha=0.38, edgecolor=SURFACE, zorder=3,
                   yerr=cu, ecolor=INK_2, capsize=2, error_kw={"linewidth": 0.8})
            ax.bar(i + 0.19, ma, width=0.36, color=color, edgecolor=SURFACE, zorder=3,
                   yerr=ca, ecolor=INK_2, capsize=2, error_kw={"linewidth": 0.8})
            ax.text(i - 0.19, mu + cu + 0.6, f"{mu:.1f}", ha="center", va="bottom", fontsize=7, color=INK_2)
            ax.text(i + 0.19, ma + ca + 0.6, f"{ma:.1f}", ha="center", va="bottom", fontsize=7, color=INK_2,
                    fontweight="semibold")
        ax.set_xticks(range(n))
        ax.set_xticklabels([SHORT_LABELS[a] for a in AGENTS], fontsize=7.5)
        ax.set_xlim(-0.6, n - 0.4)
        ax.set_ylim(0, CONFIGS[config_name].num_cells * 1.08)
        ax.grid(axis="x", visible=False)
        ax.set_title(f"{config_name} tahta", loc="left")
    axes[0].set_ylabel("Oyunu bitirmek için ortalama atış")
    from matplotlib.patches import Patch
    handles = [Patch(facecolor="#7d8fa3", alpha=0.38, label="Düzgün tahtalar (ana deney)"),
               Patch(facecolor="#7d8fa3", label="Zor rakip tahtaları")]
    fig.legend(handles=handles, loc="upper right", ncol=2, fontsize=8.5)
    fig.suptitle("Zor rakip: gemiler ajanın boş tahtada en düşük olasılık verdiği hücrelere kaydırılınca",
                 x=0.01, ha="left", fontsize=11, fontweight="semibold")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out, dpi=200)
    plt.close(fig)


def main() -> int:
    ensure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--games", type=int, default=1000, help="her tahtada oyun sayısı (varsayılan 1.000)")
    parser.add_argument("--seed", type=int, default=DEFAULT_BASE_SEED)
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--report-only", action="store_true", help="oyunları yeniden oynatma, CSV'den oku")
    args = parser.parse_args()

    results_dir = ROOT / "results"
    csv_path = results_dir / "adversarial_games.csv"
    workers = args.workers or max(1, (os.cpu_count() or 2) - 1)
    if args.report_only:
        rows = load_game_rows(csv_path)
        timing = f"oyunlar `{csv_path.relative_to(ROOT).as_posix()}` dosyasından okundu"
    else:
        t0 = time.perf_counter()
        rows = []
        for config_name in CONFIG_NAMES:
            print(f"{config_name} (zor rakip) ...", file=sys.stderr)
            result = run_experiment_parallel(CONFIGS[config_name], AGENTS, n_games=args.games,
                                             base_seed=args.seed, workers=workers, placement="adversarial",
                                             progress=True)
            rows += [replace(row, config=config_name + SUFFIX) for row in result]
        save_rows_csv(rows, csv_path)
        timing = f"{(time.perf_counter() - t0) / 60:.1f} dk ({workers} paralel işçi)"
    games = len(shots_by(rows, CONFIG_NAMES[0] + SUFFIX, MAIN))

    results: dict = {}
    lines = ["# Ek deney: zor rakip", "",
             f"Komut: `python experiments/adversarial_experiment.py --games {games}` · "
             f"Tarih: {datetime.now():%Y-%m-%d %H:%M} · Süre: {timing}", "",
             f"Zor rakip her tahta için {ADVERSARIAL_CANDIDATES} düzgün aday yerleşim çeker ve gemi hücrelerinin "
             "olasılıksal ajanın **boş tahta haritasındaki** olasılıkları toplamı en düşük olanı seçer "
             "(`amiral_batti/generator.py`, `adversarial_placements`). Tohumlar ana deneyle aynıdır "
             f"(`{args.seed}:10x10:i`); bütün ajanlar aynı {fmt_int(games)} zor tahtada oynar. Düzgün tahtalardaki "
             "değerler ana deneyden ve DataGenetics karşılaştırmasından (ilk "
             f"{fmt_int(games)} tahta) alınmıştır.", "",
             "## 1. Atış sayısı: düzgün ve zor rakip tahtaları", "",
             "Ortalama ± %95 güven aralığı (medyan). *Fark*: zor rakip − düzgün (iki ayrı tahta kümesi; güven "
             "aralığı iki ortalamanın standart hatalarından).", "",
             "| Tahta | Ajan | Düzgün | Zor rakip | Fark ± %95 GA | Değişim |",
             "|---|---|---:|---:|---:|---:|"]
    for config_name in CONFIG_NAMES:
        results[config_name] = {}
        for agent in AGENTS:
            uni = uniform_shots(config_name, agent, games)
            adv = shots_by(rows, config_name + SUFFIX, agent)
            (mu, cu), (ma, ca) = mean_ci(uni), mean_ci(adv)
            results[config_name][agent] = ((mu, cu), (ma, ca))
            diff_ci = math.sqrt(cu ** 2 + ca ** 2)
            lines.append(f"| {config_name.replace('x', '×')} | {AGENT_DESCRIPTIONS[agent]} | "
                         f"{tr(mu)} ± {tr(cu)} ({med(uni)}) | {tr(ma)} ± {tr(ca)} ({med(adv)}) | "
                         f"{signed(ma - mu)} ± {tr(diff_ci)} | %{signed(100 * (ma - mu) / mu, 1)} |")

    lines += ["", "## 2. Zor rakip tahtalarında olasılıksal ajan ve en güçlü baseline (eşleştirilmiş)", "",
              "*Tasarruf*: en güçlü baseline − olasılıksal ajan (pozitif: olasılıksal ajan daha az atış). "
              "Düzgün tahtalardaki aynı değerler ana deneyden.", "",
              "| Tahta | Düzgün: tasarruf | Zor rakip: tasarruf ± %95 GA | Zor rakip: olasılıksal daha iyi / eşit / kötü |",
              "|---|---:|---:|---:|"]
    for config_name in CONFIG_NAMES:
        uni_saving = (statistics.fmean(uniform_shots(config_name, BEST_BASELINE, games))
                      - statistics.fmean(uniform_shots(config_name, MAIN, games)))
        a = shots_by(rows, config_name + SUFFIX, MAIN)
        b = shots_by(rows, config_name + SUFFIX, BEST_BASELINE)
        diffs = [y - x for x, y in zip(a, b)]
        mean, half = mean_ci(diffs)
        paired = paired_comparison(a, b)
        lines.append(f"| {config_name.replace('x', '×')} | {signed(uni_saving)} atış | {signed(mean)} ± {tr(half)} atış | "
                     f"%{tr(100 * paired['a_better'], 1)} / %{tr(100 * paired['tie'], 1)} / "
                     f"%{tr(100 * paired['b_better'], 1)} |")

    lines += ["", "## 3. Tahtaların özellikleri", "",
              "Tahta başına ortalama. *Hücre olasılığı*: gemi hücrelerinin boş tahta haritasındaki ortalama "
              "olasılığı (düşük = ajan bu hücrelere geç bakar).", "",
              "| Tahta | Üretim | Hücre olasılığı | Kenardaki gemi hücresi | Bütünüyle kenardaki gemi | "
              "Birbirine değen gemi çifti |",
              "|---|---|---:|---:|---:|---:|"]
    for config_name in CONFIG_NAMES:
        stats = board_stats(config_name, games, args.seed)
        for name, label in (("uniform", "düzgün"), ("adversarial", "zor rakip")):
            s = stats[name]
            lines.append(f"| {config_name.replace('x', '×')} | {label} | {tr(s['mean_p'], 3)} | "
                         f"{tr(s['edge_cells'])} | {tr(s['edge_ships'])} | {tr(s['touching'])} |")

    summary = summarize(rows)
    lines += ["", "## 4. Ayrıntılı özet (zor rakip tahtaları)", "",
              summary_markdown(summary, {name: AGENT_DESCRIPTIONS[name] for name in AGENTS}), "",
              "*ms/atış, oyunlar paralel işçilerle oynatılırken ölçüldü.*"]
    out = results_dir / "adversarial_summary.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    figure = results_dir / "figures" / "zor_rakip.png"
    plot(results, figure)
    print(f"Yazıldı: {out}, {figure} ({timing})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
