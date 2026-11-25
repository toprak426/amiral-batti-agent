"""Baseline ajanları 6x6, 8x8 ve 10x10 tahtalarda 1.000'er oyunda çalıştırır.

Çalıştırma (proje kök klasöründe):

    python experiments/run_baselines.py                  # varsayılan: 1000 oyun, tohum 2026
    python experiments/run_baselines.py --games 200      # hızlı deneme

Çıktılar (``results/`` klasörü):
    baseline_games.csv     her oyunun atış sayısı ve karar süresi
    baseline_summary.csv   (tahta, ajan) başına özet istatistikler
    baseline_summary.md    sunum / rapor için Markdown tablolar
    sample_games/*.json    her tahta ve ajan için ilk 3 oyunun kaydı (tekrar izlemek için)
"""

from __future__ import annotations

import argparse
import platform
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amiral_batti.agents import AGENT_DESCRIPTIONS, BASELINE_AGENTS  # noqa: E402
from amiral_batti.config import CONFIGS  # noqa: E402
from amiral_batti.experiment import (paired_comparison, run_experiment, save_rows_csv, shots_by,  # noqa: E402
                                     summarize, summary_markdown, win_rate)
from amiral_batti.generator import DEFAULT_BASE_SEED  # noqa: E402
from amiral_batti.utils import ensure_utf8_output  # noqa: E402


def main() -> int:
    ensure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--games", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=DEFAULT_BASE_SEED)
    parser.add_argument("--configs", nargs="+", default=list(CONFIGS), choices=list(CONFIGS))
    parser.add_argument("--agents", nargs="+", default=list(BASELINE_AGENTS), choices=list(AGENT_DESCRIPTIONS))
    parser.add_argument("--out", default=str(ROOT / "results"))
    parser.add_argument("--record", type=int, default=3, help="kaydedilecek oyun sayısı (tahta ve ajan başına)")
    args = parser.parse_args()

    out = Path(args.out)
    rows = []
    start = time.perf_counter()
    for name in args.configs:
        print(f"{name}: {args.games} oyun x {len(args.agents)} ajan çalıştırılıyor...", file=sys.stderr)
        rows += run_experiment(CONFIGS[name], args.agents, n_games=args.games, base_seed=args.seed,
                               record_dir=out / "sample_games", record_games=args.record, progress=True)
    elapsed = time.perf_counter() - start

    summary = summarize(rows)
    save_rows_csv(rows, out / "baseline_games.csv")
    save_rows_csv(summary, out / "baseline_summary.csv")

    # İkili karşılaştırmalar: her tahtada hunt-target ajanları rastgele ajana ve birbirine karşı.
    pairs = [(a, b) for i, a in enumerate(args.agents) for b in args.agents[i + 1:]]
    comparison_lines = ["| Tahta | A | B | A'nın kazanma oranı | Aynı tahtada A daha iyi | Eşit | A'nın ortalama tasarrufu (atış) |",
                        "|---|---|---|---:|---:|---:|---:|"]
    for name in args.configs:
        for a, b in pairs:
            shots_a, shots_b = shots_by(rows, name, a), shots_by(rows, name, b)
            paired = paired_comparison(shots_a, shots_b)
            comparison_lines.append(
                f"| {name} | {a} | {b} | {win_rate(shots_a, shots_b):.3f} | {paired['a_better']:.3f} | "
                f"{paired['tie']:.3f} | {paired['mean_saving']:.2f} |")

    md = [
        "# Baseline sonuçları",
        "",
        f"- Tarih: {datetime.now():%Y-%m-%d %H:%M}",
        f"- Oyun sayısı: tahta başına {args.games} (bütün ajanlar aynı tahtalarda), taban tohum {args.seed}",
        f"- Python {platform.python_version()} / {platform.system()}; toplam süre {elapsed:.1f} sn",
        "- Komut: `python experiments/run_baselines.py"
        + (f" --games {args.games}" if args.games != 1000 else "")
        + (f" --seed {args.seed}" if args.seed != DEFAULT_BASE_SEED else "") + "`",
        "",
        "## Atış sayısı (oyunu bitirmek için)",
        "",
        "Ana ölçüt: oyunu bitirmek için gereken atış sayısı (düşük daha iyi). "
        "GA: ortalamanın %95 güven aralığı. ms/atış: atış başına ortalama karar süresi.",
        "",
        summary_markdown(summary, AGENT_DESCRIPTIONS),
        "",
        "## İkili karşılaştırmalar",
        "",
        "Kazanma oranı: iki ajan ayrı tahtalarda aynı anda oynar, daha az atışta bitiren kazanır "
        "(eşitlik yarım galibiyet; bütün oyun çiftleri üzerinden). "
        "'Aynı tahtada A daha iyi': aynı tahtada A'nın B'den daha az atış yaptığı oyunların oranı.",
        "",
        "\n".join(comparison_lines),
        "",
    ]
    (out / "baseline_summary.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print(f"Sonuçlar: {out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
