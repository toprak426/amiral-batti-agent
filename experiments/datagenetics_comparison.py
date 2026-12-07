"""Olasılıksal ajan ile DataGenetics'in olasılık yoğunluğu yöntemi aynı ortamda (12. hafta öncesi).

Sorumlu: **Emir Mutlu**.

Soru: DataGenetics (Berry, 2011) olasılık yoğunluğu yöntemi için 10x10'da medyan 42 atış bildiriyor;
ana deneyde olasılıksal ajanımızın medyanı 44 (ortalaması 45,0). Fark yöntemden mi, ortamdan mı geliyor?

Deney 1 — atış sayısı: iki ajan aynı tahtalarda oynar (eşleştirilmiş tasarım):

* ``probabilistic``: projenin ana yöntemi; gemiler birlikte çözülür (tam sayım / Monte Carlo).
* ``datagenetics``: DataGenetics'in yöntemi; her gemi ayrı sayılır (``amiral_batti/agents/density.py``).

Tahtalar: 6x6, 8x8 ve 10x10'da projenin **düzgün** tahta üretimi (ilk 1.000 tahta ana deneyle aynı) ve
10x10'da **sıralı yerleştirme** (gemiler büyükten küçüğe, o an boş kalan konumlardan birine; pek çok
programın kullandığı, düzgün olmayan yöntem: gemiler ortaya kayar, bkz. ``amiral_batti/generator.py``).

Deney 2 — karar uyumu: olasılıksal ajanın oyunlarında tam sayımla karar verilen turlarda DataGenetics
yoğunluğunun seçeceği hücre, tam olasılığın en olası hücresi mi? Seçilen hücrenin gerçek olasılığı en
iyiden ne kadar düşük?

Çalıştırma:  python experiments/datagenetics_comparison.py                (16 çekirdekte ~23 dk)
             python experiments/datagenetics_comparison.py --games 200    (hızlı deneme)
             python experiments/datagenetics_comparison.py --report-only  (oyunları CSV'den okur, ~2 dk)
Çıktılar:    results/datagenetics_comparison.md   özet, eşleştirilmiş karşılaştırma, karar uyumu
             results/datagenetics_games.csv       her oyun
"""

from __future__ import annotations

import argparse
import math
import os
import statistics
import sys
import time
from dataclasses import replace
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amiral_batti.agents import AGENT_DESCRIPTIONS, DensityAgent, ProbabilisticAgent  # noqa: E402
from amiral_batti.agents.probabilistic import EXACT  # noqa: E402
from amiral_batti.config import CONFIGS  # noqa: E402
from amiral_batti.experiment import (load_game_rows, paired_comparison, run_experiment_parallel,  # noqa: E402
                                     save_rows_csv, shots_by, summarize, summary_markdown)
from amiral_batti.game import GameSession  # noqa: E402
from amiral_batti.generator import DEFAULT_BASE_SEED, board_seed, generate_board  # noqa: E402
from amiral_batti.utils import ensure_utf8_output, fmt_int  # noqa: E402

AGENTS = ("probabilistic", "datagenetics")
SETTINGS = (("6x6", "uniform"), ("8x8", "uniform"), ("10x10", "uniform"), ("10x10", "sequential"))
PLACEMENT_LABELS = {"uniform": "düzgün", "sequential": "sıralı"}
PUBLISHED_MEDIAN_10X10 = 42
"""DataGenetics'in 10x10 için bildirdiği olasılık yoğunluğu medyanı (``docs/08_ana_deney_sonuclari.md``)."""

AGREEMENT_GAMES = {"6x6": 40, "8x8": 30, "10x10": 30}
"""Karar uyumu ölçümünde her tahtada oynatılan oyun sayısı (ana deneyin ilk tahtaları)."""


def setting_label(config_name: str, placement: str) -> str:
    """CSV'deki tahta etiketi: düzgün üretimde yalnızca boyut, sıralıda ``10x10_sequential``."""
    return config_name if placement == "uniform" else f"{config_name}_{placement}"


def tr(value: float, digits: int | None = 2) -> str:
    """Ondalık virgüllü sayı (Türkçe tablolar için); ``digits=None``: gereksiz sıfırlar olmadan."""
    text = f"{value:g}" if digits is None else f"{value:.{digits}f}"
    return text.replace(".", ",")


def decision_agreement(config_name: str, games: int, base_seed: int) -> dict[str, float]:
    """Olasılıksal ajanın oyunlarında tam sayımla karar verilen turlarda DataGenetics yoğunluğunun seçimi.

    Her turda yoğunluğun en yüksek hücrelerinden biri rastgele seçilir (ajanın yaptığı gibi). Döner:
    ``n`` tur sayısı; ``same`` seçilen hücrenin tam olasılığın en olası hücrelerinden biri olma olasılığı
    (``same_hunt``: aktif isabet yokken, ``same_target``: varken); ``loss`` seçilen hücrenin tam
    olasılığının en iyi hücreninkinden ortalama ne kadar düşük olduğu; ``loss_when_different`` aynı
    fark, yalnızca seçilen hücre en iyi olmadığında.
    """
    config = CONFIGS[config_name]
    density = DensityAgent()
    n = same = loss = 0.0
    split = {True: [0, 0.0], False: [0, 0.0]}          # aktif isabet var mı -> [tur, aynı karar]
    for index in range(games):
        seed = board_seed(base_seed, config, index)
        agent = ProbabilisticAgent()
        session = GameSession(agent, generate_board(config, seed=seed), agent_seed=f"{seed}:probabilistic")
        while not session.done:
            obs = session.observation
            shot = set(obs.shot_cells)
            targeting = bool(obs.active_hits)
            picks = density.compute_map(obs)[1].most_likely_cells(exclude=shot)
            session.step()                               # ajan kendi haritasıyla karar verir
            if agent.last_method != EXACT:
                continue
            exact = agent.last_map
            best = set(exact.most_likely_cells(exclude=shot))
            p_best = exact.probability(next(iter(best)))
            agree = sum(cell in best for cell in picks) / len(picks)
            n += 1
            same += agree
            loss += statistics.fmean(p_best - exact.probability(cell) for cell in picks)
            split[targeting][0] += 1
            split[targeting][1] += agree
    return {"n": n, "same": same / n, "same_hunt": split[False][1] / max(split[False][0], 1),
            "same_target": split[True][1] / max(split[True][0], 1), "loss": loss / n,
            "loss_when_different": loss / (n - same) if n > same else 0.0}


def main() -> int:
    ensure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--games", type=int, default=3000, help="her ayarda oyun sayısı (varsayılan 3.000)")
    parser.add_argument("--seed", type=int, default=DEFAULT_BASE_SEED)
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--report-only", action="store_true",
                        help="oyunları yeniden oynatma: CSV'den raporu ve karar uyumunu üret")
    args = parser.parse_args()

    results = ROOT / "results"
    csv_path = results / "datagenetics_games.csv"
    workers = args.workers or max(1, (os.cpu_count() or 2) - 1)
    if args.report_only:
        rows = load_game_rows(csv_path)
        timing = f"oyunlar `{csv_path.relative_to(ROOT).as_posix()}` dosyasından okundu"
    else:
        t0 = time.perf_counter()
        rows = []
        for config_name, placement in SETTINGS:
            print(f"{config_name} ({placement}) ...", file=sys.stderr)
            result = run_experiment_parallel(CONFIGS[config_name], AGENTS, n_games=args.games,
                                             base_seed=args.seed, workers=workers, placement=placement)
            label = setting_label(config_name, placement)
            rows += [replace(row, config=label) for row in result]
        save_rows_csv(rows, csv_path)
        timing = f"oyunlar {(time.perf_counter() - t0) / 60:.1f} dk ({workers} paralel işçi)"
    games = len(shots_by(rows, setting_label(*SETTINGS[0]), AGENTS[0]))

    print("karar uyumu ...", file=sys.stderr)
    t0 = time.perf_counter()
    agreement = {name: decision_agreement(name, count, args.seed) for name, count in AGREEMENT_GAMES.items()}
    timing += f", karar uyumu {(time.perf_counter() - t0) / 60:.1f} dk"

    summary = summarize(rows)
    by_key = {(s.config, s.agent): s for s in summary}
    lines = ["# Olasılıksal ajan ve DataGenetics olasılık yoğunluğu (aynı ortamda)", "",
             f"Sorumlu: Emir Mutlu. Komut: `python experiments/datagenetics_comparison.py --games {games}` · "
             f"Tarih: {datetime.now():%Y-%m-%d %H:%M} · Süre: {timing}", "",
             "## 1. Atış sayısı", "",
             f"Her ayarda iki ajan **aynı {fmt_int(games)} tahtada** oynar (eşleştirilmiş; taban tohum {args.seed}, "
             "ilk 1.000 düzgün tahta ana deneyle aynı). **Fark** = DataGenetics − olasılıksal ajan (pozitif: "
             "olasılıksal ajan daha az atış yapıyor); %95 güven aralığı eşleştirilmiş farkların standart "
             "hatasından. *Sıralı* tahtalarda gemiler büyükten küçüğe, o an boş kalan konumlardan birine konur "
             "(düzgün değil; gemiler ortaya kayar).", "",
             "| Tahta | Üretim | Olasılıksal ajan: ortalama (medyan) | DataGenetics: ortalama (medyan) | "
             "Fark ± %95 GA | Anlamlı mı? | Olasılıksal daha iyi / eşit / kötü |",
             "|---|---|---:|---:|---:|---|---:|"]
    for config_name, placement in SETTINGS:
        label = setting_label(config_name, placement)
        ours, theirs = by_key[(label, AGENTS[0])], by_key[(label, AGENTS[1])]
        a, b = shots_by(rows, label, AGENTS[0]), shots_by(rows, label, AGENTS[1])
        diffs = [y - x for x, y in zip(a, b)]
        half = 1.96 * statistics.stdev(diffs) / math.sqrt(len(diffs))
        mean_diff = statistics.fmean(diffs)
        paired = paired_comparison(a, b)
        significant = "evet" if abs(mean_diff) > half else "hayır"
        lines.append(
            f"| {config_name.replace('x', '×')} | {PLACEMENT_LABELS[placement]} | "
            f"{tr(ours.mean)} ({tr(ours.median, None)}) | {tr(theirs.mean)} ({tr(theirs.median, None)}) | "
            f"{'+' if mean_diff >= 0 else '−'}{tr(abs(mean_diff))} ± {tr(half)} | {significant} | "
            f"%{tr(100 * paired['a_better'], 1)} / %{tr(100 * paired['tie'], 1)} / "
            f"%{tr(100 * paired['b_better'], 1)} |")
    lines += ["", f"DataGenetics'in makalede 10×10 için bildirdiği değer: medyan {PUBLISHED_MEDIAN_10X10} atış "
                  "(kendi tahta üretimiyle).", "",
              "## 2. Karar uyumu (tam sayımın yapılabildiği turlar)", "",
              "Olasılıksal ajanın ana deney tahtalarındaki ilk oyunlarında, tam sayımla karar verilen bütün "
              "turlarda (büyük tahtalarda oyunun sonları). *Aynı karar*: DataGenetics yoğunluğunun en yüksek "
              "hücrelerinden rastgele seçilen hücrenin, tam olasılığın en olası hücrelerinden biri olma "
              "olasılığı. *Olasılık kaybı*: seçilen hücrenin tam olasılığının en iyi hücreninkinden ortalama "
              "ne kadar düşük olduğu. Monte Carlo örneklemenin aynı ölçütleri: `results/sampling_vs_exact.md`.", "",
              "| Tahta | Oyun | Tur | Aynı karar | Arama / hedef turlarında | Olasılık kaybı | "
              "Seçim en iyi değilken kayıp |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for name, stats in agreement.items():
        lines.append(f"| {name.replace('x', '×')} | {AGREEMENT_GAMES[name]} | {fmt_int(int(stats['n']))} | "
                     f"%{tr(100 * stats['same'], 1)} | %{tr(100 * stats['same_hunt'], 1)} / "
                     f"%{tr(100 * stats['same_target'], 1)} | {tr(stats['loss'], 4)} | "
                     f"{tr(stats['loss_when_different'], 3)} |")
    lines += ["", "Ayrı sayım, gemilerin birbirini dışlamasını hesaba katmadığı için olasılıkları doğru ölçeklemez; "
                  "ama hücrelerin sırasını büyük ölçüde korur. Açgözlü kural yalnızca en yüksek hücreye baktığından "
                  "iki yöntemin atış sayıları birbirine çok yakındır.", "",
              "## 3. Ayrıntılı özet", "",
              summary_markdown(summary, {name: AGENT_DESCRIPTIONS[name] for name in AGENTS}), "",
              "*ms/atış, oyunlar paralel işçilerle oynatılırken ölçüldü; işlemci paylaşımı yüzünden tek süreç "
              "ölçümünden yüksektir (`results/decision_time.md`).*"]
    out = results / "datagenetics_comparison.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Yazıldı: {out} ({timing})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
