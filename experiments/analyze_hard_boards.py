"""Ajanların en çok zorlandığı tahtaların incelenmesi (10. hafta).

Sorumlu: **Bertuğ Has**.

Sorular:
1. Zor tahtalar her ajan için mi zor? (Ajanların aynı tahtalardaki atış sayılarının korelasyonu)
2. Zor tahtaları ne ayırıyor? Tahta özellikleri:
   * **bitişik gemi çifti**: birbirine değen gemi çifti sayısı,
   * **kenar hücresi**: tahtanın kenarındaki gemi hücresi sayısı,
   * **kenardaki gemi**: bütünüyle kenar boyunca uzanan gemi sayısı.
3. Olasılıksal ajan zor tahtalarda zamanını nerede kaybediyor? Son bulunan gemi hangisi, son gemi
   bulunmadan önce kaç atış harcanıyor? (En zor %5 ve rastgele bir karşılaştırma grubu yeniden oynatılır.)

Girdi:    results/main_games.csv (run_main_experiment.py)
Çıktılar: results/hard_boards.md, results/figures/zor_tahtalar.png
Çalıştırma: python experiments/analyze_hard_boards.py
"""

from __future__ import annotations

import math
import random
import statistics
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from amiral_batti.agents import make_agent  # noqa: E402
from amiral_batti.board import Board, ShotResult, neighbors  # noqa: E402
from amiral_batti.config import CONFIGS, get_config  # noqa: E402
from amiral_batti.experiment import load_game_rows  # noqa: E402
from amiral_batti.game import GameSession  # noqa: E402
from amiral_batti.generator import random_placements  # noqa: E402
from amiral_batti.render import render_observation  # noqa: E402
from amiral_batti.utils import ensure_utf8_output  # noqa: E402

MAIN = "probabilistic"
COMPARE = ("hunt_target_plus", "oracle", "random")


def board_from_seed(config, seed: str) -> Board:
    return Board(config.size, random_placements(config.size, config.ship_lengths, random.Random(seed)))


def features(board: Board) -> dict[str, float]:
    n = board.size
    ships = board.placements
    touching = 0
    for i in range(len(ships)):
        for j in range(i + 1, len(ships)):
            other = set(ships[j].cells)
            if any(nb in other for cell in ships[i].cells for nb in neighbors(cell, n)):
                touching += 1

    def on_edge(cell):
        return cell[0] in (0, n - 1) or cell[1] in (0, n - 1)

    edge_cells = sum(on_edge(c) for p in ships for c in p.cells)
    edge_ships = sum(all(on_edge(c) for c in p.cells) for p in ships)
    return {"touching": touching, "edge_cells": edge_cells, "edge_ships": edge_ships}


def pearson(xs, ys) -> float:
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy) if sx and sy else 0.0


def replay(args):
    """Olasılıksal ajanın oyununu yeniden oynatır: son bulunan gemi ve ona kadar geçen atış."""
    config_name, seed = args
    config = get_config(config_name)
    board = board_from_seed(config, seed)
    session = GameSession(make_agent(MAIN), board, agent_seed=f"{seed}:{MAIN}")
    session.run()
    first_hit = {}
    for index, outcome in enumerate(session.history, start=1):
        if outcome.result is not ShotResult.MISS:
            ship = board.ship_at(outcome.cell)
            first_hit.setdefault(ship, index)
    last_ship = max(first_hit, key=first_hit.get)
    return {"seed": seed, "shots": session.shots, "last_length": last_ship.length,
            "last_found_at": first_hit[last_ship],
            "misses": sum(o.result is ShotResult.MISS for o in session.history),
            "render": render_observation(session.observation, board)}


def main() -> int:
    ensure_utf8_output()
    rows = load_game_rows(ROOT / "results" / "main_games.csv")
    configs = [c for c in CONFIGS if any(r.config == c for r in rows)]
    lines = ["# Ajanların en çok zorlandığı tahtalar", "",
             "Sorumlu: Bertuğ Has (10. hafta). Veri: ana deney (`results/main_games.csv`), olasılıksal ajan. "
             "Komut: `python experiments/analyze_hard_boards.py`", ""]
    plot_data = {}
    with ProcessPoolExecutor() as pool:
        for name in configs:
            config = CONFIGS[name]
            by_game = {}
            for r in rows:
                if r.config == name:
                    by_game.setdefault(r.game, {"seed": r.board_seed})[r.agent] = r.shots
            games = sorted(by_game)
            shots = [by_game[g][MAIN] for g in games]
            feats = [features(board_from_seed(config, by_game[g]["seed"])) for g in games]
            k = max(1, len(games) // 20)                                        # en zor / en kolay %5
            order = sorted(range(len(games)), key=lambda i: shots[i])
            easy, hard = order[:k], order[-k:]

            lines += [f"## {name}", "",
                      "**1. Zor tahta herkes için zor mu?** Olasılıksal ajanın atış sayısının aynı tahtalarda "
                      "diğer ajanlarla korelasyonu:", ""]
            for other in COMPARE:
                corr = pearson(shots, [by_game[g][other] for g in games])
                lines.append(f"- {other}: r = {corr:.2f}")
            lines += ["", "**2. Zor tahtaları ne ayırıyor?**", "",
                      "| Özellik | En kolay %5 | Bütün tahtalar | En zor %5 | Atış ile korelasyon |",
                      "|---|---:|---:|---:|---:|"]
            names = {"touching": "Bitişik gemi çifti", "edge_cells": "Kenardaki gemi hücresi",
                     "edge_ships": "Bütünüyle kenardaki gemi"}
            for key, label in names.items():
                values = [f[key] for f in feats]
                lines.append(f"| {label} | {statistics.fmean(values[i] for i in easy):.2f} | "
                             f"{statistics.fmean(values):.2f} | {statistics.fmean(values[i] for i in hard):.2f} | "
                             f"{pearson(values, shots):.2f} |")
            lines.append(f"| **Atış (olasılıksal ajan)** | {statistics.fmean(shots[i] for i in easy):.1f} | "
                         f"{statistics.fmean(shots):.1f} | {statistics.fmean(shots[i] for i in hard):.1f} | – |")

            groups = {"edge_ships": {}, "touching": {}}
            for f, s in zip(feats, shots):
                groups["edge_ships"].setdefault(min(f["edge_ships"], 3), []).append(s)
                groups["touching"].setdefault(min(f["touching"], 3), []).append(s)
            plot_data[name] = groups

            # 3. Yeniden oynatma: en zor %5 ve rastgele bir karşılaştırma grubu.
            rng = random.Random(f"karsilastirma:{name}")
            sample = rng.sample(range(len(games)), min(len(games), 4 * k))
            hard_runs = list(pool.map(replay, [(name, by_game[games[i]]["seed"]) for i in hard]))
            sample_runs = list(pool.map(replay, [(name, by_game[games[i]]["seed"]) for i in sample]))

            def describe(runs):
                last = Counter(r["last_length"] for r in runs)
                share = {length: 100 * count / len(runs) for length, count in sorted(last.items())}
                gap = statistics.fmean(r["shots"] - r["last_found_at"] for r in runs)
                found = statistics.fmean(r["last_found_at"] for r in runs)
                return share, found, gap

            hard_share, hard_found, hard_gap = describe(hard_runs)
            sample_share, sample_found, sample_gap = describe(sample_runs)
            lengths = sorted(set(hard_share) | set(sample_share))
            lines += ["", "**3. Zaman nerede kaybediliyor?** Son bulunan geminin uzunluğu ve son gemiye ilk "
                      "isabetin kaçıncı atışta geldiği (olasılıksal ajan, yeniden oynatma):", "",
                      "| Grup | " + " | ".join(f"Son gemi {L}'lik" for L in lengths) +
                      " | Son gemi bulunduğu atış | Son gemiyi bitirmek |",
                      "|---|" + "---:|" * (len(lengths) + 2),
                      f"| En zor %5 ({len(hard_runs)} tahta) | " +
                      " | ".join(f"%{hard_share.get(L, 0):.0f}" for L in lengths) +
                      f" | {hard_found:.1f} | {hard_gap:.1f} atış |",
                      f"| Rastgele {len(sample_runs)} tahta | " +
                      " | ".join(f"%{sample_share.get(L, 0):.0f}" for L in lengths) +
                      f" | {sample_found:.1f} | {sample_gap:.1f} atış |", ""]
            worst = max(hard_runs, key=lambda r: r["shots"])
            lines += [f"En zor tahta (`{worst['seed']}`, {worst['shots']} atış, {worst['misses']} ıskalama; "
                      f"son bulunan gemi {worst['last_length']}'lik, {worst['last_found_at']}. atışta):", "",
                      "```", worst["render"], "```", ""]

    lines += ["Yorum: `docs/08_ana_deney_sonuclari.md` §4.", ""]
    (ROOT / "results" / "hard_boards.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

    from plot_style import INK, INK_2, SURFACE, apply_style, plt
    apply_style()
    rows_spec = (("edge_ships", "Bütünüyle kenardaki gemi sayısı"), ("touching", "Bitişik gemi çifti sayısı"))
    fig, axes = plt.subplots(len(rows_spec), len(plot_data), figsize=(12, 7.2), squeeze=False)
    for col, (name, groups_by_feature) in enumerate(plot_data.items()):
        for row, (feature, label) in enumerate(rows_spec):
            ax = axes[row][col]
            groups = groups_by_feature[feature]
            keys = sorted(groups)
            means = [statistics.fmean(groups[k]) for k in keys]
            bars = ax.bar(range(len(keys)), means, color="#7b4fd6", edgecolor=SURFACE, linewidth=1.5, width=0.6)
            for bar, k, mean in zip(bars, keys, means):
                ax.text(bar.get_x() + bar.get_width() / 2, mean + 0.3, f"{mean:.1f}\n(n={len(groups[k])})",
                        ha="center", va="bottom", fontsize=7.5, color=INK_2)
            ax.set_xticks(range(len(keys)))
            ax.set_xticklabels([f"{k}" if k < 3 else "3+" for k in keys])
            ax.set_xlabel(label, fontsize=9)
            ax.set_ylim(0, max(means) * 1.3)
            ax.grid(axis="x", visible=False)
            if row == 0:
                ax.set_title(name, loc="left")
            if col == 0:
                ax.set_ylabel("Ortalama atış")
    fig.suptitle("Olasılıksal ajan: kenara yerleşmiş gemiler atış sayısını artırıyor, bitişik gemiler etkilemiyor",
                 x=0.01, ha="left", fontsize=11, color=INK, fontweight="semibold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(ROOT / "results" / "figures" / "zor_tahtalar.png", dpi=200)
    plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
