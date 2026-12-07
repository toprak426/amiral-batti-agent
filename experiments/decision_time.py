"""Karar süresinin tek süreçte ölçülmesi (11. hafta, ana deneyin tamamlayıcısı).

Sorumlu: **Recep Eray Genç**.

Ana deney 15 paralel işçiyle çalıştığı için oradaki süreler işlemci paylaşımı yüzünden yüksektir.
Bu betik aynı tahtaların ilk 100'ünde, makinede başka iş yokken ve tek süreçte karar süresini ölçer.

Çalıştırma:  python experiments/decision_time.py      (makine boşken)
Çıktı:       results/decision_time.md
"""

from __future__ import annotations

import platform
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amiral_batti.agents import AGENT_DESCRIPTIONS  # noqa: E402
from amiral_batti.config import CONFIGS  # noqa: E402
from amiral_batti.experiment import run_experiment  # noqa: E402
from amiral_batti.utils import ensure_utf8_output  # noqa: E402

AGENTS = ("hunt_target_plus", "probabilistic", "oracle")
GAMES = 100


def main() -> int:
    ensure_utf8_output()
    lines = ["# Karar süresi (tek süreç)", "",
             f"Sorumlu: Recep Eray Genç (11. hafta). Ana deneyin ilk {GAMES} tahtası, tek süreç, "
             f"Python {platform.python_version()} / {platform.system()}. Komut: `python experiments/decision_time.py`",
             "", "| Tahta | Ajan | ms/atış (ortalama) | Oyun başına toplam (sn, medyan) | En uzun tek karar (ms) |",
             "|---|---|---:|---:|---:|"]
    for name, config in CONFIGS.items():
        rows = run_experiment(config, list(AGENTS), n_games=GAMES)
        for agent in AGENTS:
            part = [r for r in rows if r.agent == agent]
            per_shot = sum(r.total_time_ms for r in part) / sum(r.shots for r in part)
            per_game = statistics.median(r.total_time_ms for r in part) / 1000
            longest = max(r.max_time_ms for r in part)
            def fmt(value: float) -> str:
                return f"{value:.2f}" if value >= 0.1 else f"{value:.4f}"

            lines.append(f"| {name} | {AGENT_DESCRIPTIONS[agent]} | {fmt(per_shot)} | {fmt(per_game)} | "
                         f"{fmt(longest)} |")
            print(lines[-1], file=sys.stderr)
    lines += ["", "En uzun tek karar, boş tahta haritasının bir kez hesaplandığı ilk atışı da içerir "
              "(sonraki oyunlarda bu harita önbellekten gelir).", ""]
    (ROOT / "results" / "decision_time.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
