"""Olasılıksal ajan bir oyunda, adım adım (final raporu §5).

Ana deneyin 6x6 tahtalarından, olasılıksal ajanın **medyan atışla** bitirdiği ilk tahta yeniden
oynatılır (aynı tahta tohumu ve ajan tohumu: oyun ana deneydekiyle birebir aynıdır). Her kararda
ajanın kullandığı harita (`agent.last_map`) okunur: yöntem, tutarlı yerleşim sayısı, seçilen hücrenin
olasılığı ve sonuç. Ayrıca 10x10'da medyan bir oyunun kararları (Monte Carlo -> tam sayım geçişi).

Çalıştırma:  python experiments/plot_game_walkthrough.py
Çıktılar:    results/game_walkthrough.md          bütün kararların tablosu (6x6 ve 10x10)
             results/figures/oyun_adim_adim.png   6x6 oyunun altı anı (olasılık haritaları)
"""

from __future__ import annotations

import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from plot_style import BLUE_RAMP, INK, INK_2, MUTED, NEUTRAL, SURFACE, apply_style, plt  # noqa: E402

from amiral_batti.agents import make_agent  # noqa: E402
from amiral_batti.agents.probabilistic import EXACT, METHOD_LABELS, MONTE_CARLO  # noqa: E402
from amiral_batti.board import ShotResult  # noqa: E402
from amiral_batti.config import CONFIGS  # noqa: E402
from amiral_batti.experiment import load_game_rows  # noqa: E402
from amiral_batti.game import GameSession  # noqa: E402
from amiral_batti.generator import generate_board  # noqa: E402
from amiral_batti.observation import CellState  # noqa: E402
from amiral_batti.utils import ensure_utf8_output, fmt_int  # noqa: E402

CMAP = LinearSegmentedColormap.from_list("mavi", BLUE_RAMP)
SUNK = "#b3261e"
HIT = "#eb6834"
RESULT_TR = {ShotResult.MISS: "ıskalama", ShotResult.HIT: "isabet", ShotResult.SUNK: "battı"}


def tr(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def median_board(config_name: str) -> tuple[int, str, int]:
    """Olasılıksal ajanın medyan atışla bitirdiği ilk ana deney tahtası: (oyun, tohum, atış)."""
    rows = [r for r in load_game_rows(ROOT / "results" / "main_games.csv")
            if r.config == config_name and r.agent == "probabilistic"]
    median = round(statistics.median(r.shots for r in rows))
    row = min((r for r in rows if r.shots == median), key=lambda r: r.game)
    return row.game, row.board_seed, median


def play(config_name: str):
    """Oyunu yeniden oynatır; her karar için (gözlem kopyası, harita, yöntem, sonuç) döndürür."""
    game, seed, median = median_board(config_name)
    board = generate_board(CONFIGS[config_name], seed=seed)
    agent = make_agent("probabilistic")
    session = GameSession(agent, board, agent_seed=f"{seed}:probabilistic")
    steps = []
    while not session.done:
        before = session.observation.copy()
        outcome = session.step()
        steps.append({"obs": before, "map": agent.last_map, "method": agent.last_method, "outcome": outcome,
                      "active_hits": len(before.active_hits), "remaining": before.remaining_ship_lengths})
    assert session.shots == median, "yeniden oynatılan oyun ana deneyle aynı olmalı"
    return {"game": game, "seed": seed, "shots": session.shots, "board": board, "steps": steps}


def decision_rows(steps) -> list[str]:
    lines = ["| # | Durum | Yöntem | Yerleşim / örnek | Seçilen hücre | P(seçilen) | 2. en olası | Sonuç |",
             "|---:|---|---|---:|---|---:|---:|---|"]
    for i, s in enumerate(steps, start=1):
        pmap, obs, out = s["map"], s["obs"], s["outcome"]
        probs = sorted((pmap.probability(c) for c in obs.unshot_cells()), reverse=True)
        mode = "hedef" if s["active_hits"] else "arama"
        count = fmt_int(pmap.total) + (" yerleşim" if s["method"] == EXACT else " örnek")
        result = RESULT_TR[out.result] + (f" ({out.sunk_ship.length}'lik gemi)" if out.sunk_ship else "")
        lines.append(f"| {i} | {mode} | {METHOD_LABELS[s['method']]} | {count} | {out.label} | "
                     f"{tr(pmap.probability(out.cell), 3)} | {tr(probs[1], 3) if len(probs) > 1 else '–'} | {result} |")
    return lines


def draw(ax, step, number: int, title: str) -> None:
    obs, pmap, out = step["obs"], step["map"], step["outcome"]
    n = obs.size
    for r in range(n):
        for c in range(n):
            state = obs.state_of((r, c))
            if state is CellState.UNKNOWN:
                p = pmap.probability((r, c))
                color = CMAP(min(p / 0.75, 1.0))
                text, fg = f"{p:.2f}", "white" if p > 0.4 else INK
            elif state is CellState.MISS:
                color, text, fg = NEUTRAL, "•", MUTED
            else:
                color, text, fg = (SUNK if state is CellState.SUNK else HIT), "X", "white"
            ax.add_patch(Rectangle((c, r), 1, 1, facecolor=color, edgecolor=SURFACE, linewidth=2))
            ax.text(c + 0.5, r + 0.5, text, ha="center", va="center", fontsize=8.5 if len(text) > 1 else 11,
                    color=fg, fontweight="bold" if (r, c) == out.cell else "normal")
    r, c = out.cell
    ax.add_patch(Rectangle((c + 0.05, r + 0.05), 0.9, 0.9, fill=False, edgecolor=INK, linewidth=2.4))
    ax.set_xlim(0, n)
    ax.set_ylim(n, 0)
    ax.set_aspect("equal")
    ax.set_xticks([k + 0.5 for k in range(n)])
    ax.set_xticklabels([chr(65 + k) for k in range(n)], fontsize=8)
    ax.set_yticks([k + 0.5 for k in range(n)])
    ax.set_yticklabels([str(k + 1) for k in range(n)], fontsize=8)
    ax.tick_params(length=0)
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.xaxis.tick_top()
    result = RESULT_TR[out.result]
    ax.set_title(f"{title}\n{number}. atış: {out.label} (P = {tr(pmap.probability(out.cell))}) → {result}",
                 loc="left", fontsize=9.5, pad=18)
    ax.set_xlabel(f"{fmt_int(pmap.total)} tutarlı yerleşim", fontsize=8.5, color=INK_2, labelpad=6)


def key_moments(steps) -> list[tuple[int, str]]:
    """Altı an: başlangıç, ilk isabet sonrası, hedefleme, ilk batış sonrası, son arama, son atış."""
    results = [s["outcome"].result for s in steps]
    first_hit = next(i for i, r in enumerate(results) if r is not ShotResult.MISS)
    first_sunk = next(i for i, r in enumerate(results) if r is ShotResult.SUNK)
    after_hit = first_hit + 1
    targeting = next((i for i in range(after_hit + 1, first_sunk + 1) if steps[i]["active_hits"]), first_sunk)
    after_sunk = min(first_sunk + 1, len(steps) - 1)
    last_search = max((i for i, s in enumerate(steps) if not s["active_hits"] and i > after_sunk),
                      default=len(steps) - 2)
    picks = [(0, "(a) Boş tahta"), (after_hit, "(b) İlk isabetten sonra"),
             (targeting, "(c) Hedefleme"), (after_sunk, "(d) İlk gemi battıktan sonra"),
             (last_search, "(e) Son geminin aranması"), (len(steps) - 1, "(f) Son atış")]
    seen, out = set(), []
    for index, title in picks:
        if index not in seen:
            seen.add(index)
            out.append((index, title))
    return out


def main() -> int:
    ensure_utf8_output()
    apply_style()
    small = play("6x6")
    large = play("10x10")

    moments = key_moments(small["steps"])
    cols = 3
    rows = (len(moments) + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(12.5, 5.0 * rows))
    for ax, (index, title) in zip(axes.flat, moments):
        draw(ax, small["steps"][index], index + 1, title)
    for ax in list(axes.flat)[len(moments):]:
        ax.axis("off")
    fig.suptitle(f"Olasılıksal ajan bir 6x6 oyunda (tahta {small['seed']}, {small['shots']} atış = medyan)",
                 x=0.01, y=0.995, ha="left", fontsize=11.5, color=INK, fontweight="bold")
    fig.text(0.01, 0.006, "Hücredeki sayı: ajanın o anda hesapladığı gemi olasılığı (tam sayım). • ıskalama, "
             "turuncu X isabet, kırmızı X batan gemi, siyah çerçeve: ajanın ateş ettiği hücre.",
             fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.025, 1, 0.965), h_pad=5.0)
    figure = ROOT / "results" / "figures" / "oyun_adim_adim.png"
    fig.savefig(figure, dpi=180)
    plt.close(fig)

    def method_share(steps):
        mc = sum(s["method"] == MONTE_CARLO for s in steps)
        return mc, len(steps) - mc

    mc, exact = method_share(large["steps"])
    switch = next((i + 1 for i, s in enumerate(large["steps"]) if s["method"] == EXACT), None)
    lines = ["# Olasılıksal ajan bir oyunda, adım adım", "",
             "Komut: `python experiments/plot_game_walkthrough.py` · Grafik: `results/figures/oyun_adim_adim.png`", "",
             "Ana deney tahtalarından olasılıksal ajanın medyan atışla bitirdiği ilk tahta, aynı tohumlarla "
             "yeniden oynatıldı (oyun ana deneydekiyle aynı). *Durum*: aktif (batmamış gemiye ait) isabet yoksa "
             "arama, varsa hedef. *P(seçilen)*: ajanın ateş ettiği hücrenin o anki olasılığı; *2. en olası*: "
             "ateş edilmemiş hücreler arasında ikinci en yüksek olasılık.", "",
             f"## 6×6: tahta `{small['seed']}`, {small['shots']} atış (medyan)", "",
             "Gerçek yerleşim: " + ", ".join(f"{p.length}'lik {p.label}" for p in small["board"].placements), "",
             *decision_rows(small["steps"]), "",
             f"## 10×10: tahta `{large['seed']}`, {large['shots']} atış (medyan)", "",
             "Gerçek yerleşim: " + ", ".join(f"{p.length}'lik {p.label}" for p in large["board"].placements), "",
             f"Kararların {mc}'i Monte Carlo (1.000 örnek; ilk atışta boş tahta haritası 50.000 örnek), {exact}'i "
             f"tam sayımla verildi; ajan {switch}. atışta ilk kez tam sayıma geçti.", "",
             *decision_rows(large["steps"])]
    out = ROOT / "results" / "game_walkthrough.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Yazıldı: {out}, {figure}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
