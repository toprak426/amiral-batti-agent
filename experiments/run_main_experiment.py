"""Ana deney: bütün ajanlar üç tahta boyutunda 1.000'er oyunda (11. hafta).

Sorumlu: **Recep Eray Genç**.

Ajanlar: rastgele, hunt-target (klasik), hunt-target + dama, hunt-target + dama + batan gemi,
olasılıksal ajan (tam sayım + Monte Carlo) ve oracle (üst sınır). Bütün ajanlar aynı 1.000 tahtada
oynar (taban tohum 2026; baseline deneyiyle aynı tahtalar). Kaydedilenler: atış sayısı, karar süresi,
rövanşlı maçlarla kazanma oranları ve oracle'a uzaklık.

Çalıştırma:  python experiments/run_main_experiment.py              (16 çekirdekte ~10 dk)
             python experiments/run_main_experiment.py --games 100  (hızlı deneme)
Çıktılar:    results/main_games.csv           her oyun
             results/main_summary.csv/.md     özet tablolar, kazanma oranları, oracle'a uzaklık
             results/main_win_rates.csv       bütün ajan çiftleri için maç kazanma oranı
             results/main_method_usage.md     olasılıksal ajanın hangi turda hangi yöntemi kullandığı
             results/sample_games/*.json      olasılıksal ajan ve oracle için örnek oyun kayıtları
"""

from __future__ import annotations

import argparse
import csv
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amiral_batti.agents import AGENT_DESCRIPTIONS, ALL_AGENTS, BASELINE_AGENTS, ProbabilisticAgent  # noqa: E402
from amiral_batti.config import CONFIGS, get_config  # noqa: E402
from amiral_batti.experiment import (gap_closed, paired_comparison, run_experiment,  # noqa: E402
                                     run_experiment_parallel, save_rows_csv, shots_by, summarize,
                                     summary_markdown)
from amiral_batti.game import GameSession  # noqa: E402
from amiral_batti.generator import DEFAULT_BASE_SEED, generate_boards  # noqa: E402
from amiral_batti.match import match_win_rates, win_rate_matrix  # noqa: E402
from amiral_batti.utils import ensure_utf8_output  # noqa: E402

MAIN = "probabilistic"
ORACLE = "oracle"


def method_usage_chunk(args):
    """Olasılıksal ajanın oyunlarda kullandığı yöntemlerin sayımı (tam sayım / Monte Carlo / yaklaşık)."""
    config_name, start, count, base_seed = args
    config = get_config(config_name)
    totals = {"exact": 0, "monte_carlo": 0, "approx": 0}
    for seed, board in generate_boards(config, count, base_seed=base_seed, start=start):
        agent = ProbabilisticAgent()
        GameSession(agent, board, agent_seed=f"{seed}:{MAIN}").run()
        for key, value in agent.method_counts.items():
            totals[key] += value
    return totals


def main() -> int:
    ensure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--games", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=DEFAULT_BASE_SEED)
    parser.add_argument("--configs", nargs="+", default=list(CONFIGS), choices=list(CONFIGS))
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--usage-games", type=int, default=200, help="yöntem kullanımı için oyun sayısı")
    args = parser.parse_args()

    out = ROOT / "results"
    agents = list(ALL_AGENTS)
    rows = []
    timings = {}
    for name in args.configs:
        print(f"{name}: {args.games} oyun x {len(agents)} ajan", file=sys.stderr)
        t0 = time.perf_counter()
        rows += run_experiment_parallel(CONFIGS[name], agents, n_games=args.games, base_seed=args.seed,
                                        workers=args.workers, progress=True)
        timings[name] = time.perf_counter() - t0
        run_experiment(CONFIGS[name], [MAIN, ORACLE], n_games=3, base_seed=args.seed,
                       record_dir=out / "sample_games", record_games=3)
    save_rows_csv(rows, out / "main_games.csv")
    summary = summarize(rows)
    save_rows_csv(summary, out / "main_summary.csv")

    # Yöntem kullanımı (paralel, ayrı oyunlar: aynı tahtaların ilk usage_games tanesi).
    usage = {}
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for name in args.configs:
            step = max(1, args.usage_games // 16)
            jobs = [(name, s, min(step, args.usage_games - s), args.seed) for s in range(0, args.usage_games, step)]
            totals = {"exact": 0, "monte_carlo": 0, "approx": 0}
            for part in pool.map(method_usage_chunk, jobs):
                for key in totals:
                    totals[key] += part[key]
            usage[name] = totals

    win_rows = []
    md = [
        "# Ana deney sonuçları",
        "",
        "Sorumlu: Recep Eray Genç (11. hafta). Tablolar ve grafikler: Bertuğ Has (`experiments/plot_main_results.py`).",
        "",
        f"- Tarih: {datetime.now():%Y-%m-%d %H:%M}",
        f"- Oyun sayısı: tahta başına {args.games}; bütün ajanlar aynı tahtalarda (taban tohum {args.seed})",
        f"- Python {platform.python_version()} / {platform.system()}; süre: "
        + ", ".join(f"{k} {v / 60:.1f} dk" for k, v in timings.items()) + " (paralel)",
        "- Komut: `python experiments/run_main_experiment.py`",
        "",
    ]
    by = {(s.config, s.agent): s for s in summary}
    for name in args.configs:
        part = [s for s in summary if s.config == name]
        best_base = min(BASELINE_AGENTS, key=lambda a: by[(name, a)].mean)
        main_s, oracle_s, base_s, rand_s = by[(name, MAIN)], by[(name, ORACLE)], by[(name, best_base)], by[(name, "random")]
        gap = gap_closed(base_s.mean, main_s.mean, oracle_s.mean)
        gap_random = gap_closed(rand_s.mean, main_s.mean, oracle_s.mean)
        paired = paired_comparison(shots_by(rows, name, MAIN), shots_by(rows, name, best_base))
        shots = {a: shots_by(rows, name, a) for a in agents}
        matrix = win_rate_matrix(shots, agents)
        for (a, b), value in matrix.items():
            win_rows.append({"config": name, "agent": a, "opponent": b, "match_win_rate": round(value, 4)})
        first = match_win_rates(shots[MAIN], shots[best_base])["first_player_win_rate"]
        total_usage = sum(usage[name].values()) or 1
        md += [
            f"## {name}", "",
            summary_markdown(part, AGENT_DESCRIPTIONS), "",
            f"- **Olasılıksal ajan**, en güçlü baseline'dan ({AGENT_DESCRIPTIONS[best_base]}) ortalamada "
            f"**{base_s.mean - main_s.mean:.2f} atış (%{100 * (base_s.mean - main_s.mean) / base_s.mean:.1f})** daha az "
            f"atış yapıyor; aynı tahtada oyunların %{100 * paired['a_better']:.1f}'inde daha iyi, "
            f"%{100 * paired['tie']:.1f}'inde eşit, %{100 * paired['b_better']:.1f}'inde daha kötü.",
            f"- **Oracle'a uzaklık:** olasılıksal ajan, en güçlü baseline ile oracle arasındaki farkın "
            f"**%{100 * gap:.0f}**'ini, rastgele ajan ile oracle arasındaki farkın %{100 * gap_random:.0f}'ini kapatıyor "
            f"(oracle: {oracle_s.mean:.2f} atış).",
            f"- **Yöntem kullanımı** (ilk {args.usage_games} oyun, olasılıksal ajan): kararların "
            f"%{100 * usage[name]['exact'] / total_usage:.1f}'i tam sayım, %{100 * usage[name]['monte_carlo'] / total_usage:.1f}'i "
            f"Monte Carlo, %{100 * usage[name]['approx'] / total_usage:.2f}'i yaklaşık yöntem.",
            "",
            "**Maç kazanma oranları** (satırdaki ajanın sütundaki ajana karşı; rövanşlı maçlar, "
            f"{args.games} maç; ilk başlayanın kazanma oranı olasılıksal ajan - en güçlü baseline maçlarında %{100 * first:.1f}):",
            "",
            "| | " + " | ".join(AGENT_DESCRIPTIONS[b].split(" (")[0] for b in agents) + " |",
            "|---|" + "---:|" * len(agents),
        ]
        for a in agents:
            cells = ["–" if a == b else f"{matrix[(a, b)]:.2f}" for b in agents]
            md.append(f"| {AGENT_DESCRIPTIONS[a].split(' (')[0]} | " + " | ".join(cells) + " |")
        md.append("")
    with (out / "main_win_rates.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["config", "agent", "opponent", "match_win_rate"])
        writer.writeheader()
        writer.writerows(win_rows)
    (out / "main_summary.md").write_text("\n".join(md), encoding="utf-8")
    usage_lines = ["# Olasılıksal ajanın yöntem kullanımı", "",
                   "| Tahta | Karar sayısı | Tam sayım | Monte Carlo | Yaklaşık |", "|---|---:|---:|---:|---:|"]
    for name, totals in usage.items():
        total = sum(totals.values()) or 1
        usage_lines.append(f"| {name} | {total} | %{100 * totals['exact'] / total:.1f} | "
                           f"%{100 * totals['monte_carlo'] / total:.1f} | %{100 * totals['approx'] / total:.2f} |")
    (out / "main_method_usage.md").write_text("\n".join(usage_lines) + "\n", encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
