# Değerlendirme metrikleri ve deney protokolü

> Sorumlu: **Bertuğ Has** (2. hafta: deney betiği ve metriklerin kesinleştirilmesi)
>
> Kod: `amiral_batti/experiment.py`, `experiments/run_baselines.py` · Testler: `tests/test_experiment.py`

## 1. Deney protokolü

| Karar | Seçim | Neden |
|---|---|---|
| Tahta boyutları | 6×6 (3-2-2), 8×8 (4-3-3-2), 10×10 (5-4-3-3-2) | Öneri; 10×10 klasik oyun ve DataGenetics ile aynı |
| Oyun sayısı | Tahta başına **1.000** | Ortalamanın %95 güven aralığı ±0,2–0,8 atış (ölçüldü) |
| Tahta üretimi | Düzgün dağılımlı reddetmeli örnekleme, tohum `2026:<tahta>:<i>` | Tekrarlanabilir; ajanların önsel varsayımıyla tutarlı |
| Eşleştirme | **Bütün ajanlar aynı 1.000 tahtada** oynar | Ajanlar arası fark tahta şansından değil yöntemden gelir; varyans düşer |
| Ajan rastgeleliği | Her oyunda `tahta_tohumu:ajan_adı` ile yeniden tohumlanır | Tek bir oyun bile ayrı olarak birebir tekrar üretilebilir |
| Kayıt | Her (tahta, ajan) için ilk 3 oyun JSON olarak | Demo ve hata ayıklama için tekrar izlenebilir |
| Ortam bilgisi | Python sürümü, işletim sistemi, toplam süre sonuç dosyasına yazılır | Süre ölçümleri donanıma bağlıdır |

## 2. Metrikler (kesinleşmiş)

### M1 — Atış sayısı (ana ölçüt)

Oyunu bitirmek (bütün gemileri batırmak) için yapılan atış sayısı. Raporlanacaklar:
**ortalama ± %95 güven aralığı** (`1,96 · s / √n`), **medyan**, standart sapma, en az / en çok,
10. ve 90. yüzdelik, ve dağılımın tamamı için **tamamlanma eğrisi** (k atış içinde biten oyunların
yüzdesi; DataGenetics'in kullandığı gösterim).

### M2 — Karar süresi

Yalnızca ajanın `select_shot` çağrısı ölçülür (`time.perf_counter`); ortamın atışı işlemesi dahil
değildir. Raporlanacak: **atış başına ortalama ms** (toplam süre / toplam atış) ve oyun içindeki en
uzun karar. Baseline ajanlarda ~0,0004 ms'dir. Olasılıksal ajanda 6×6'da atış başına ~9 ms'dir
(`results/probabilistic_6x6_summary.md`); asıl maliyet burada görülür.

### M3 — Oracle'a uzaklık (kapatılan fark oranı)

```
                 baseline − yöntem
kapatılan  =  -----------------------         (0 = baseline kadar, 1 = oracle kadar iyi)
                 baseline − oracle
```

Ortalama atış sayıları üzerinden hesaplanır (`experiment.gap_closed`). **Baseline olarak en güçlü
baseline (`hunt_target_plus`)** kullanılacak; böylece yöntemin katkısı abartılmaz. Rastgele ajana
göre değer de ayrıca verilecek.

### M4 — Kazanma oranı (ikili karşılaştırma)

İki ajan **ayrı tahtalarda aynı anda** oynar; gemileri daha az atışta bitiren kazanır, eşitlik
yarım galibiyet sayılır (sıra avantajı olmadığı varsayılır). A'nın her oyunu B'nin her oyunuyla
eşleştirilerek

```
kazanma(A, B) = P(A < B) + 0,5 · P(A = B)
```

tahmin edilir (`experiment.win_rate`; Mann–Whitney U istatistiğinin normalize hâli). Bütün
`n × m` çift kullanıldığından tek bir rastgele eşleştirmeden daha kararlıdır.
Ek olarak **aynı tahtada** karşılaştırma (`paired_comparison`): A'nın daha az atış yaptığı tahta
oranı ve ortalama atış tasarrufu.

### M5 — Doğruluk–hız ödünleşimi (Monte Carlo deneyinde)

Örnek sayısı `N ∈ {10, 30, 100, 300, 1.000, 3.000}` için: ortalama atış sayısı (M1), atış başına
süre (M2) ve 6×6'da tam olasılıklara göre hata (en büyük mutlak fark). Sonuç bir "atış sayısı –
süre" eğrisi olarak çizilecek.

### İstatistiksel anlamlılık (öneri)

Ajanlar aynı tahtalarda oynadığından farklar eşleştirilmiştir; ortalama farkın güven aralığı ya da
Wilcoxon işaretli sıra testi kullanılabilir. 1.000 oyunla baseline'lar arasındaki farkların tamamı
güven aralıklarının çok dışındadır (bkz. `results/baseline_summary.md`).

## 3. Kullanım

```bash
python experiments/run_baselines.py                 # 3 tahta x 1.000 oyun x 4 ajan (birkaç saniye)
python experiments/run_baselines.py --games 200 --configs 10x10 --agents random hunt_target
python experiments/plot_baselines.py                # grafikler
```

Programdan:

```python
from amiral_batti.config import CONFIG_10X10
from amiral_batti.experiment import run_experiment, summarize, summary_markdown, win_rate, shots_by

satirlar = run_experiment(CONFIG_10X10, ["random", "hunt_target"], n_games=1000)
print(summary_markdown(summarize(satirlar)))
print(win_rate(shots_by(satirlar, "10x10", "hunt_target"), shots_by(satirlar, "10x10", "random")))
```

Yeni bir ajan (ör. olasılıksal ajan) `amiral_batti/agents/__init__.py` içindeki `AGENT_FACTORIES`
sözlüğüne eklendiği anda aynı betikle, aynı tahtalarda ölçülebilir.

## 4. Çıktı dosyaları

| Dosya | İçerik |
|---|---|
| `results/baseline_games.csv` | Her oyun: tahta, oyun no, tahta tohumu, ajan, atış, toplam/ortalama/en uzun karar süresi |
| `results/baseline_summary.csv` | (tahta, ajan) başına özet istatistikler |
| `results/baseline_summary.md` | Sunum ve rapor için tablolar + ikili karşılaştırmalar |
| `results/probabilistic_<tahta>_games.csv` | Olasılıksal ajan + baseline'lar, aynı tahtalarda her oyun (`run_probabilistic.py`) |
| `results/probabilistic_<tahta>_summary.md` | Olasılıksal ajanın özet tablosu ve baseline'lara karşı ikili karşılaştırmaları |
| `results/sample_games/*.json` | Tekrar izlenebilir oyun kayıtları |
| `results/figures/*.png` | Grafikler |
