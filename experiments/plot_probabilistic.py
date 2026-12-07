"""Olasılıksal ajan ile baseline'ların 6x6 karşılaştırma grafiği.

Çalıştırma:  python experiments/plot_probabilistic.py
Girdi:       results/probabilistic_6x6_games.csv  (run_probabilistic.py üretir)
Çıktı:       results/figures/olasiliksal_6x6.png
             (solda ortalama atış, sağda tamamlanma eğrisi)
"""

from __future__ import annotations

import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from plot_style import AGENT_COLORS, AGENT_LABELS, INK_2, MUTED, SURFACE, apply_style, plt  # noqa: E402

from amiral_batti.config import CONFIGS  # noqa: E402
from amiral_batti.experiment import load_game_rows, shots_by  # noqa: E402
from amiral_batti.utils import ensure_utf8_output  # noqa: E402

CONFIG = "6x6"


def main() -> int:
    ensure_utf8_output()
    apply_style()
    source = ROOT / "results" / f"probabilistic_{CONFIG}_games.csv"
    if not source.exists():
        print("Önce deneyi çalıştırın: python experiments/run_probabilistic.py")
        return 1
    rows = load_game_rows(source)
    agents = [a for a in AGENT_COLORS if any(r.agent == a for r in rows)]
    cells = CONFIGS[CONFIG].num_cells
    n_games = len(shots_by(rows, CONFIG, agents[0]))

    fig, (left, right) = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw={"width_ratios": [1, 1.25]})

    # Sol: ortalama atış (yatay çubuk, en iyi en altta).
    means = {a: statistics.fmean(shots_by(rows, CONFIG, a)) for a in agents}
    order = sorted(agents, key=lambda a: -means[a])
    ys = range(len(order))
    left.barh(list(ys), [means[a] for a in order], color=[AGENT_COLORS[a] for a in order],
              edgecolor=SURFACE, linewidth=1.5, height=0.65, zorder=3)
    for y, agent in zip(ys, order):
        left.text(means[agent] + 0.4, y, f"{means[agent]:.1f}", va="center", fontsize=9, color=INK_2)
    left.set_yticks(list(ys))
    left.set_yticklabels([AGENT_LABELS[a] for a in order])
    left.set_xlim(0, cells)
    left.set_xlabel("Oyunu bitirmek için ortalama atış (düşük daha iyi)")
    left.grid(axis="y", visible=False)
    games_text = f"{n_games:,}".replace(",", ".")
    left.set_title(f"Ortalama atış ({CONFIG}, {games_text} oyun)", loc="left")

    # Sağ: tamamlanma eğrisi.
    for agent in agents:
        shots = sorted(shots_by(rows, CONFIG, agent))
        xs = list(range(cells + 1))
        curve, j = [], 0
        for x in xs:
            while j < len(shots) and shots[j] <= x:
                j += 1
            curve.append(100 * j / len(shots))
        right.plot(xs, curve, color=AGENT_COLORS[agent], linewidth=2.4 if agent == "probabilistic" else 1.6,
                   label=AGENT_LABELS[agent], zorder=4 if agent == "probabilistic" else 3)
    right.axhline(50, color=MUTED, linewidth=0.8, zorder=2)
    right.text(0.5, 51.5, "medyan", fontsize=8, color=MUTED)
    right.set_xlim(0, cells)
    right.set_ylim(0, 101)
    right.set_xlabel("Atış sayısı")
    right.set_ylabel("Bitmiş oyunların oranı (%)")
    right.set_title("Tamamlanma eğrisi (sola yakın eğri daha iyi)", loc="left")
    right.legend(loc="upper left", fontsize=8.5)

    fig.tight_layout()
    out = ROOT / "results" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"olasiliksal_{CONFIG}.png", dpi=200)
    plt.close(fig)
    print(f"Grafik kaydedildi: {out / f'olasiliksal_{CONFIG}.png'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
