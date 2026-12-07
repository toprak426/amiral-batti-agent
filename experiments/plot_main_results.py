"""Ana deney sonuçlarının tablo ve grafikleri (11. hafta).

Sorumlu: **Bertuğ Has**.

Girdi:   results/main_games.csv, results/main_win_rates.csv   (run_main_experiment.py üretir)
Çıktılar:
    results/figures/ana_ortalama_atis.png   tahta ve ajan başına ortalama atış
    results/figures/ana_tamamlanma.png      atış sayısı dağılımı (tamamlanma eğrisi)
    results/figures/ana_karar_suresi.png    atış başına karar süresi (log ölçek)
    results/figures/ana_kazanma_orani.png   10x10'da ajan çiftleri arasında maç kazanma oranı

Çalıştırma: python experiments/plot_main_results.py
"""

from __future__ import annotations

import csv
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from plot_style import AGENT_COLORS, AGENT_LABELS, INK, INK_2, MUTED, SURFACE, apply_style, plt  # noqa: E402

from amiral_batti.config import CONFIGS  # noqa: E402
from amiral_batti.experiment import load_game_rows, shots_by  # noqa: E402
from amiral_batti.utils import ensure_utf8_output  # noqa: E402

DIVERGING = LinearSegmentedColormap.from_list("kazanma", ["#d03b3b", "#f0efec", "#2a78d6"])


def mean_shots(rows, agents, configs, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(12, 5))
    n = len(agents)
    slot = 0.84 / n
    for i, agent in enumerate(agents):
        means = [statistics.fmean(shots_by(rows, c, agent)) for c in configs]
        xs = [k + (i - (n - 1) / 2) * slot for k in range(len(configs))]
        bars = ax.bar(xs, means, width=slot, color=AGENT_COLORS[agent], label=AGENT_LABELS[agent],
                      edgecolor=SURFACE, linewidth=1.5, zorder=3)
        for bar, mean in zip(bars, means):
            ax.text(bar.get_x() + bar.get_width() / 2, mean + 1.0, f"{mean:.1f}", ha="center", va="bottom",
                    fontsize=7.5, color=INK_2)
    ax.set_xticks(range(len(configs)))
    ax.set_xticklabels([f"{c}  ({CONFIGS[c].num_cells} hücre)\ngemiler: {', '.join(map(str, CONFIGS[c].ship_lengths))}"
                        for c in configs])
    ax.set_ylabel("Oyunu bitirmek için ortalama atış")
    ax.set_ylim(0, 105)
    ax.set_xlim(-0.5, len(configs) - 0.5)
    ax.grid(axis="x", visible=False)
    ax.set_title("Ana deney: bütün ajanlar aynı 1.000 tahtada (düşük daha iyi)", loc="left", fontsize=11)
    ax.legend(ncol=3, loc="upper left", fontsize=8.5, handlelength=1.2)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def completion(rows, agents, configs, out: Path) -> None:
    fig, axes = plt.subplots(1, len(configs), figsize=(13, 4.4), sharey=True)
    for ax, config in zip(axes, configs):
        cells = CONFIGS[config].num_cells
        for agent in agents:
            shots = sorted(shots_by(rows, config, agent))
            ys, j = [], 0
            for x in range(cells + 1):
                while j < len(shots) and shots[j] <= x:
                    j += 1
                ys.append(100 * j / len(shots))
            ax.plot(range(cells + 1), ys, color=AGENT_COLORS[agent], linewidth=2, label=AGENT_LABELS[agent])
        ax.axhline(50, color=MUTED, linewidth=0.8)
        ax.set_title(f"{config} tahta", loc="left")
        ax.set_xlim(0, cells)
        ax.set_ylim(0, 101)
        ax.set_xlabel("Atış sayısı")
    axes[0].set_ylabel("Bitmiş oyunların oranı (%)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.suptitle("Atış sayısı dağılımı: k atış içinde biten oyunların yüzdesi (sola yakın eğri daha iyi; yatay çizgi: medyan)",
                 x=0.01, y=0.985, ha="left", fontsize=10.5, color=INK, fontweight="semibold")
    fig.legend(handles, labels, ncol=6, loc="upper left", bbox_to_anchor=(0.005, 0.93), fontsize=8.5)
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    fig.savefig(out, dpi=200)
    plt.close(fig)


def decision_time(rows, agents, configs, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(12, 4.6))
    n = len(agents)
    slot = 0.84 / n
    for i, agent in enumerate(agents):
        values = []
        for c in configs:
            part = [r for r in rows if r.config == c and r.agent == agent]
            values.append(sum(r.total_time_ms for r in part) / max(1, sum(r.shots for r in part)))
        xs = [k + (i - (n - 1) / 2) * slot for k in range(len(configs))]
        bars = ax.bar(xs, values, width=slot, color=AGENT_COLORS[agent], label=AGENT_LABELS[agent],
                      edgecolor=SURFACE, linewidth=1.5, zorder=3)
        for bar, value in zip(bars, values):
            text = f"{value:.1f}" if value >= 0.1 else f"{value:.4f}"
            ax.text(bar.get_x() + bar.get_width() / 2, value * 1.15, text, ha="center", va="bottom",
                    fontsize=7, color=INK_2, rotation=90 if value < 0.1 else 0)
    ax.set_yscale("log")
    ax.set_ylim(1e-4, 2e3)
    ax.set_xticks(range(len(configs)))
    ax.set_xticklabels(configs)
    ax.set_ylabel("Atış başına karar süresi (ms, log ölçek)")
    ax.grid(axis="x", visible=False)
    ax.set_title("Karar süresi: olasılıksal ajan ve oracle binlerce kat yavaş ama < 0,1 sn "
                 "(ana deney, 15 paralel işçi; tek süreç: results/decision_time.md)", loc="left", fontsize=10)
    ax.legend(ncol=3, loc="upper left", fontsize=8.5, handlelength=1.2)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def win_rates(path: Path, agents, config: str, out: Path) -> None:
    table = {}
    with path.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["config"] == config:
                table[(row["agent"], row["opponent"])] = float(row["match_win_rate"])
    n = len(agents)
    fig, ax = plt.subplots(figsize=(8.6, 6.6))
    grid = [[table.get((a, b), 0.5) if a != b else 0.5 for b in agents] for a in agents]
    ax.imshow(grid, cmap=DIVERGING, vmin=0, vmax=1)
    for i, a in enumerate(agents):
        for j, b in enumerate(agents):
            text = "–" if a == b else f"{grid[i][j]:.2f}"
            value = grid[i][j]
            ax.text(j, i, text, ha="center", va="center", fontsize=10,
                    color="white" if (a != b and abs(value - 0.5) > 0.3) else INK)
    labels = [AGENT_LABELS[a].replace(" + ", "\n+ ").replace(" (", "\n(") for a in agents]
    ax.set_xticks(range(n))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel("Rakip")
    ax.set_ylabel("Ajan")
    ax.grid(False)
    ax.set_title(f"{config}: maç kazanma oranı (satır, sütuna karşı; rövanşlı 1.000 maç)\n"
                 "mavi: kazanır · gri: başa baş · kırmızı: kaybeder", loc="left", fontsize=10)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def main() -> int:
    ensure_utf8_output()
    apply_style()
    source = ROOT / "results" / "main_games.csv"
    if not source.exists():
        print("Önce ana deneyi çalıştırın: python experiments/run_main_experiment.py")
        return 1
    rows = load_game_rows(source)
    configs = [c for c in CONFIGS if any(r.config == c for r in rows)]
    agents = [a for a in AGENT_COLORS if any(r.agent == a for r in rows)]
    out = ROOT / "results" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    mean_shots(rows, agents, configs, out / "ana_ortalama_atis.png")
    completion(rows, agents, configs, out / "ana_tamamlanma.png")
    decision_time(rows, agents, configs, out / "ana_karar_suresi.png")
    win_rates(ROOT / "results" / "main_win_rates.csv", agents, configs[-1], out / "ana_kazanma_orani.png")
    print(f"Grafikler kaydedildi: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
