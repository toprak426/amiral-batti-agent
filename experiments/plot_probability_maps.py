"""CSP + olasılık fonksiyonunun çıktısı: 6x6 tahtada hücre olasılık haritaları.

Üç durum (öneri metnindeki örnek):
  (a) boş tahta,
  (b) D4 isabet; C4 ve D3 ıskalama  -> E4 ve D5 simetri gereği eşit,
  (c) (b) + F4 ıskalama              -> yatay 3'lük gemi imkânsızlaşır, D5 öne geçer.

Çalıştırma:  python experiments/plot_probability_maps.py
Çıktı:       results/figures/olasilik_haritalari_6x6.png
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from plot_style import BLUE_RAMP, INK, INK_2, MUTED, NEUTRAL, SURFACE, apply_style, plt  # noqa: E402

from amiral_batti.board import ShotOutcome, ShotResult, cell_to_label, label_to_cell  # noqa: E402
from amiral_batti.csp import BacktrackingSolver, BattleshipCSP  # noqa: E402
from amiral_batti.observation import CellState, Observation  # noqa: E402
from amiral_batti.probability import cell_probabilities  # noqa: E402
from amiral_batti.utils import ensure_utf8_output, fmt_int  # noqa: E402

CMAP = LinearSegmentedColormap.from_list("mavi", BLUE_RAMP)


def observation(misses=(), hits=()) -> Observation:
    obs = Observation(6, (3, 2, 2))
    for label in misses:
        obs.apply(ShotOutcome(label_to_cell(label), ShotResult.MISS))
    for label in hits:
        obs.apply(ShotOutcome(label_to_cell(label), ShotResult.HIT))
    return obs


def draw(ax, obs: Observation, title: str) -> None:
    solver = BacktrackingSolver(BattleshipCSP.from_observation(obs))
    pmap = cell_probabilities(solver.solutions(), obs.size)
    best = set(pmap.most_likely_cells(exclude=obs.shot_cells))
    n = obs.size
    for r in range(n):
        for c in range(n):
            state = obs.state_of((r, c))
            if state is CellState.UNKNOWN:
                p = pmap.probability((r, c))
                color = CMAP(p / 0.75 if p < 0.75 else 1.0)
                text, fg = f"{p:.2f}", "white" if p > 0.4 else INK
            else:
                color = NEUTRAL
                text = "X" if state is CellState.HIT else "•"
                fg = INK if state is CellState.HIT else MUTED
            ax.add_patch(Rectangle((c, r), 1, 1, facecolor=color, edgecolor=SURFACE, linewidth=2))
            ax.text(c + 0.5, r + 0.5, text, ha="center", va="center", fontsize=9 if len(text) > 1 else 12,
                    color=fg, fontweight="semibold" if (r, c) in best or state is CellState.HIT else "normal")
            if (r, c) in best:
                ax.add_patch(Rectangle((c + 0.06, r + 0.06), 0.88, 0.88, fill=False, edgecolor=INK, linewidth=2))
    ax.set_xlim(0, n)
    ax.set_ylim(n, 0)
    ax.set_aspect("equal")
    ax.set_xticks([c + 0.5 for c in range(n)])
    ax.set_xticklabels([chr(65 + c) for c in range(n)])
    ax.set_yticks([r + 0.5 for r in range(n)])
    ax.set_yticklabels([str(r + 1) for r in range(n)])
    ax.tick_params(length=0)
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.xaxis.tick_top()
    best_text = ", ".join(cell_to_label(c) for c in sorted(best))
    ax.set_title(title, loc="left", pad=24)
    ax.set_xlabel(f"{fmt_int(pmap.total)} tutarlı yerleşim · en olası: {best_text}",
                  fontsize=9, color=INK_2, labelpad=8)


def main() -> int:
    ensure_utf8_output()
    apply_style()
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.9))
    draw(axes[0], observation(), "(a) Boş tahta")
    draw(axes[1], observation(misses=["C4", "D3"], hits=["D4"]), "(b) D4 isabet; C4, D3 ıskalama")
    draw(axes[2], observation(misses=["C4", "D3", "F4"], hits=["D4"]), "(c) (b) + F4 ıskalama")
    fig.suptitle("6x6 tahta (gemiler 3, 2, 2): CSP ile bulunan bütün yerleşimlerden hücre olasılıkları",
                 x=0.01, y=0.985, ha="left", fontsize=11, color=INK, fontweight="semibold")
    fig.text(0.01, 0.015, "Hücredeki sayı: o hücrede gemi olma olasılığı. • ıskalama, X isabet, "
             "çerçeve: ajanın ateş edeceği en olası hücre. Koyu mavi = yüksek olasılık.",
             fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.07, 1, 0.93))
    out = ROOT / "results" / "figures" / "olasilik_haritalari_6x6.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Grafik kaydedildi: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
