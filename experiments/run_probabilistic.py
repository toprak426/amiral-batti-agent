"""Olasılıksal ajanı baseline'larla aynı tahtalarda karşılaştırır (9. hafta deneyi).

Çalıştırma (proje kök klasöründe):

    python experiments/run_probabilistic.py                 # 6x6, 1.000 oyun, tohum 2026
    python experiments/run_probabilistic.py --games 200     # hızlı deneme

Baseline deneyiyle (``run_baselines.py``) aynı taban tohum kullanıldığından tahtalar aynıdır;
karşılaştırma eşleştirilmiştir. 9. haftada tam sayım yalnızca 6x6'da yapılabildiği için
varsayılan tahta 6x6'dır; 8x8 ve 10x10 (yaklaşık yönteme düşerek) ``--configs`` ile denenebilir,
asıl karşılaştırmaları Monte Carlo eklendikten sonra 11. haftada yapılacaktır.

Çıktılar (``results/`` klasörü):
    probabilistic_<tahta>_games.csv    her oyunun atış sayısı ve karar süresi (bütün ajanlar)
    probabilistic_<tahta>_summary.md   özet tablo ve olasılıksal ajanın ikili karşılaştırmaları
    sample_games/<tahta>_probabilistic_oyun000k.json   ilk 3 oyunun kaydı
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

MAIN = "probabilistic"


def main() -> int:
    ensure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--games", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=DEFAULT_BASE_SEED)
    parser.add_argument("--configs", nargs="+", default=["6x6"], choices=list(CONFIGS))
    parser.add_argument("--out", default=str(ROOT / "results"))
    parser.add_argument("--record", type=int, default=3, help="kaydedilecek oyun sayısı (yalnızca olasılıksal ajan)")
    args = parser.parse_args()

    out = Path(args.out)
    agents = list(BASELINE_AGENTS) + [MAIN]
    for name in args.configs:
        config = CONFIGS[name]
        print(f"{name}: {args.games} oyun x {len(agents)} ajan çalıştırılıyor...", file=sys.stderr)
        start = time.perf_counter()
        rows = run_experiment(config, agents, n_games=args.games, base_seed=args.seed, progress=True)
        # Örnek oyun kayıtları yalnızca yeni ajan için (baseline kayıtları zaten var).
        run_experiment(config, [MAIN], n_games=args.record, base_seed=args.seed,
                       record_dir=out / "sample_games", record_games=args.record)
        elapsed = time.perf_counter() - start

        summary = summarize(rows)
        save_rows_csv(rows, out / f"probabilistic_{name}_games.csv")

        comparison = ["| Rakip | Olasılıksal ajanın kazanma oranı | Aynı tahtada daha iyi | Eşit | Daha kötü | "
                      "Ortalama tasarruf (atış) |",
                      "|---|---:|---:|---:|---:|---:|"]
        main_shots = shots_by(rows, name, MAIN)
        for other in BASELINE_AGENTS:
            other_shots = shots_by(rows, name, other)
            paired = paired_comparison(main_shots, other_shots)
            comparison.append(
                f"| {AGENT_DESCRIPTIONS[other]} | {win_rate(main_shots, other_shots):.3f} | "
                f"{paired['a_better']:.3f} | {paired['tie']:.3f} | {paired['b_better']:.3f} | "
                f"{paired['mean_saving']:.2f} |")

        by_agent = {s.agent: s for s in summary}
        best_base = min(BASELINE_AGENTS, key=lambda a: by_agent[a].mean)
        gain = 100 * (by_agent[best_base].mean - by_agent[MAIN].mean) / by_agent[best_base].mean
        gain_random = 100 * (by_agent["random"].mean - by_agent[MAIN].mean) / by_agent["random"].mean

        md = [
            f"# Olasılıksal ajan sonuçları ({name})",
            "",
            f"- Tarih: {datetime.now():%Y-%m-%d %H:%M}",
            f"- Oyun sayısı: {args.games} (bütün ajanlar aynı tahtalarda; `run_baselines.py` ile aynı "
            f"tahtalar), taban tohum {args.seed}",
            f"- Python {platform.python_version()} / {platform.system()}; toplam süre {elapsed:.1f} sn",
            "- Komut: `python experiments/run_probabilistic.py"
            + (f" --games {args.games}" if args.games != 1000 else "")
            + (f" --seed {args.seed}" if args.seed != DEFAULT_BASE_SEED else "")
            + (f" --configs {name}" if args.configs != ["6x6"] else "") + "`",
            "",
            "## Atış sayısı (oyunu bitirmek için)",
            "",
            "Düşük daha iyi. GA: ortalamanın %95 güven aralığı. ms/atış: atış başına ortalama karar süresi.",
            "",
            summary_markdown(summary, AGENT_DESCRIPTIONS),
            "",
            f"Olasılıksal ajan, en güçlü baseline'a ({AGENT_DESCRIPTIONS[best_base]}) göre ortalamada "
            f"**%{gain:.1f}**, rastgele ajana göre **%{gain_random:.1f}** daha az atış yapıyor.",
            "",
            "## Olasılıksal ajanın ikili karşılaştırmaları",
            "",
            "Kazanma oranı: iki ajan ayrı tahtalarda aynı anda oynar, daha az atışta bitiren kazanır "
            "(eşitlik yarım galibiyet). 'Aynı tahtada daha iyi / eşit / daha kötü': aynı tahtada oynanan "
            "oyunların oranları. Ortalama tasarruf: aynı tahtada rakibe göre ortalama kaç atış daha az.",
            "",
            "\n".join(comparison),
            "",
        ]
        (out / f"probabilistic_{name}_summary.md").write_text("\n".join(md), encoding="utf-8")
        print("\n".join(md))
    print(f"Sonuçlar: {out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
