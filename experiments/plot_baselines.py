"""Baseline sonuçlarının grafikleri (results/baseline_games.csv dosyasından).

Çalıştırma:  python experiments/plot_baselines.py
Çıktılar:    results/figures/baseline_ortalama_atis.png
             results/figures/baseline_tamamlanma_egrisi.png
"""

from __future__ import annotations

import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from plot_style import (AGENT_COLORS, AGENT_LABELS, INK, INK_2, MUTED, SURFACE, apply_style,  # noqa: E402
                        plt)

from amiral_batti.config import CONFIGS  # noqa: E402
from amiral_batti.experiment import load_game_rows, shots_by  # noqa: E402
from amiral_batti.utils import ensure_utf8_output  # noqa: E402


def mean_shots_chart(rows, agents, configs, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    n = len(agents)
    slot = 0.8 / n
    for i, agent in enumerate(agents):
        means = [statistics.fmean(shots_by(rows, c, agent)) for c in configs]
        xs = [k + (i - (n - 1) / 2) * slot for k in range(len(configs))]
        bars = ax.bar(xs, means, width=slot, color=AGENT_COLORS[agent], label=AGENT_LABELS[agent],
                      edgecolor=SURFACE, linewidth=1.5, zorder=3)
        for bar, mean in zip(bars, means):
            ax.text(bar.get_x() + bar.get_width() / 2, mean + 1.2, f"{mean:.1f}", ha="center", va="bottom",
                    fontsize=8, color=INK_2)
    ax.set_xticks(range(len(configs)))
    ax.set_xticklabels([f"{c}  ({CONFIGS[c].num_cells} hücre)\ngemiler: {', '.join(map(str, CONFIGS[c].ship_lengths))}"
                        for c in configs])
    ax.set_ylabel("Oyunu bitirmek için ortalama atış")
    ax.set_ylim(0, 105)
    ax.set_xlim(-0.5, len(configs) - 0.5)
    ax.grid(axis="x", visible=False)
    ax.set_title("Baseline ajanlar: oyunu bitirmek için gereken ortalama atış sayısı (1.000 oyun, düşük daha iyi)",
                 loc="left", fontsize=10.5)
    ax.legend(ncol=n, loc="upper left", bbox_to_anchor=(0, -0.16), fontsize=8.5, handlelength=1.2)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def completion_chart(rows, agents, configs, out: Path) -> None:
    fig, axes = plt.subplots(1, len(configs), figsize=(12, 4.2), sharey=True)
    for ax, config in zip(axes, configs):
        cells = CONFIGS[config].num_cells
        for agent in agents:
            shots = sorted(shots_by(rows, config, agent))
            xs = list(range(0, cells + 1))
            ys, j = [], 0
            for x in xs:
                while j < len(shots) and shots[j] <= x:
                    j += 1
                ys.append(100 * j / len(shots))
            ax.plot(xs, ys, color=AGENT_COLORS[agent], linewidth=2, label=AGENT_LABELS[agent], zorder=3)
            if config == configs[-1]:
                median = statistics.median(shots)
                ax.plot([median], [50], "o", color=AGENT_COLORS[agent], markersize=6,
                        markeredgecolor=SURFACE, markeredgewidth=1.5, zorder=4)
                ax.annotate(f"{median:g}", (median, 50), textcoords="offset points", xytext=(0, 7),
                            ha="center", fontsize=8, color=INK_2)
        ax.axhline(50, color=MUTED, linewidth=0.8, zorder=2)
        ax.set_title(f"{config} tahta", loc="left")
        ax.set_xlim(0, cells)
        ax.set_ylim(0, 101)
        ax.set_xlabel("Atış sayısı")
    axes[0].set_ylabel("Bitmiş oyunların oranı (%)")
    axes[-1].text(1, 51.5, "medyan", ha="left", va="bottom", fontsize=8, color=MUTED,
                  transform=axes[-1].get_yaxis_transform())
    handles, labels = axes[0].get_legend_handles_labels()
    fig.suptitle("Tamamlanma eğrisi: k atış içinde biten oyunların yüzdesi (sola yakın eğri daha iyi; "
                 "10x10'daki noktalar medyan)", x=0.01, y=0.985, ha="left", fontsize=10.5, color=INK,
                 fontweight="semibold")
    fig.legend(handles, labels, ncol=len(agents), loc="upper left", bbox_to_anchor=(0.005, 0.93), fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(out, dpi=200)
    plt.close(fig)


def main() -> int:
    ensure_utf8_output()
    apply_style()
    source = ROOT / "results" / "baseline_games.csv"
    if not source.exists():
        print("Önce deneyleri çalıştırın: python experiments/run_baselines.py")
        return 1
    rows = load_game_rows(source)
    configs = [c for c in CONFIGS if any(r.config == c for r in rows)]
    agents = [a for a in AGENT_COLORS if any(r.agent == a for r in rows)]
    out = ROOT / "results" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    mean_shots_chart(rows, agents, configs, out / "baseline_ortalama_atis.png")
    completion_chart(rows, agents, configs, out / "baseline_tamamlanma_egrisi.png")
    print(f"Grafikler kaydedildi: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
