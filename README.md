# Amiral Battı: Olasılıksal Gemi Bulma Ajanı

*Yapay Zekâ dersi projesi · Grup 2 · Emir Mutlu, Toprak Gürsoy, Furkan Aydın, Recep Eray Genç, Bertuğ Has*

Amiral Battı'da rakip gemilerini **en az atışla** bulan bir yapay zekâ ajanı. Ajan her atıştan sonra
ıskalama, isabet ve batan gemi bilgilerinden **gözlemlerle çelişmeyen bütün gemi yerleşimlerini**
kısıt tatmini (CSP) ile çıkarır, her hücrenin gemi içerme olasılığını hesaplar ve en olası hücreye
ateş eder. Rastgele ve hunt-target ajanlarıyla 6×6, 8×8 ve 10×10 tahtalarda karşılaştırılır.
Proje, Stanford CS221 Go ve Trip Planner örnek projelerinden esinlenmiştir. Makine öğrenmesi yoktur;
ajan arama, kısıt tatmini ve olasılıksal çıkarımla karar verir.

> **Durum:** 9. hafta tamamlandı. Oyun ortamı, baseline ajanlar ve 1.000'er oyunluk deneyler, CSP
> modeli ve geri izlemeli çözücü, hücre olasılığı fonksiyonu, kayıt sistemi ve demo hazır.
> **Olasılıksal ajan** da hazır: 6×6'da en güçlü baseline'dan %10,8 daha az atış yapıyor.
> Sıradaki iş Monte Carlo örnekleme ve oracle ajanı (10. hafta). Ayrıntı ve görev eşlemesi:
> [docs/00_ilerleme_ozeti.md](docs/00_ilerleme_ozeti.md)

## Hızlı başlangıç

```bash
python -m venv .venv
.venv\Scripts\activate                 # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python -m pytest                       # 159 test
streamlit run app/streamlit_app.py     # demo arayüzü
```

Komut satırı:

```bash
python -m amiral_batti play --config 6x6 --agent hunt_target --board-seed 7 --steps
python -m amiral_batti play --config 6x6 --agent probabilistic --board-seed 7 --steps
python -m amiral_batti csp --config 6x6 --hit D4 --miss C4 D3            # CSP + olasılık haritası
python -m amiral_batti replay results/sample_games/10x10_hunt_target_plus_oyun0000.json --all
```

Deneyler ve grafikler:

```bash
python experiments/run_baselines.py          # 3 tahta x 1.000 oyun x 4 ajan -> results/
python experiments/count_layouts.py          # tutarlı yerleşim sayıları -> results/layout_counts.md
python experiments/plot_baselines.py         # results/figures/baseline_*.png
python experiments/plot_probability_maps.py  # results/figures/olasilik_haritalari_6x6.png
python experiments/run_probabilistic.py      # olasılıksal ajan + baseline'lar, 6x6 x 1.000 oyun
python experiments/plot_probabilistic.py     # results/figures/olasiliksal_6x6.png
```

## Sonuçlar

### Baseline ajanlar

Oyunu bitirmek için ortalama atış (1.000 oyun, bütün ajanlar aynı tahtalarda):

| Tahta | Rastgele | Hunt-target (klasik) | + dama deseni | + dama + batan gemi bilgisi |
|---|---:|---:|---:|---:|
| 6×6 (3, 2, 2) | 32,3 | 24,0 | 22,2 | **20,2** |
| 8×8 (4, 3, 3, 2) | 60,0 | 42,2 | 39,7 | **35,5** |
| 10×10 (5, 4, 3, 3, 2) | 95,3 | 66,2 | 60,5 | **53,7** |

10×10'da rastgele ajanın medyanı 97'dir; DataGenetics analiziyle (97) aynıdır. Boş tahtada
gözlemlerle tutarlı yerleşim sayısı 6×6'da 56.824, 8×8'de 19.999.324 (CSP ile tam sayım),
10×10'da ≈ 15 milyardır (Monte Carlo tahmini). Tam tablolar: [results/](results/).

![Ortalama atış](results/figures/baseline_ortalama_atis.png)

### Olasılıksal ajan (9. hafta)

**Olasılıksal ajan (CSP + hücre olasılığı), 6×6, aynı 1.000 tahta:** ortalama **18,0** atış
(medyan 18, en kötü 27). En güçlü baseline 20,2 atışta kalıyor; olasılıksal ajan ondan %10,8 daha
az atış yapıyor. Karar süresi atış başına ~9 ms. Ayrıntı:
[results/probabilistic_6x6_summary.md](results/probabilistic_6x6_summary.md).

![Olasılıksal ajan, 6x6](results/figures/olasiliksal_6x6.png)

## Klasör yapısı

```
amiral_batti/        Python paketi (yalnızca standart kütüphane)
  board.py config.py observation.py game.py generator.py
  agents/            ortak ajan arayüzü, rastgele, hunt-target ve olasılıksal ajan
  csp/               CSP modeli ve geri izlemeli çözücü
  probability.py     hücre olasılıkları
  recording.py       oyun kaydı ve tekrar oynatma
  experiment.py      deney altyapısı ve metrikler
  cli.py             python -m amiral_batti ...
app/                 Streamlit demo arayüzü
experiments/         deney ve grafik betikleri
results/             deney çıktıları, grafikler, örnek oyun kayıtları
tests/               pytest testleri
docs/                proje belgeleri
```

## Belgeler

| Belge | İçerik |
|---|---|
| [00 İlerleme özeti](docs/00_ilerleme_ozeti.md) | Görev → çıktı eşlemesi, öne çıkan sonuçlar, sunum akışı |
| [01 İlgili çalışmalar](docs/01_ilgili_calismalar.md) | Stanford Go, Trip Planner, DataGenetics |
| [02 PEAS ve ortam](docs/02_peas_ve_ortam.md) | PEAS, ortam özellikleri, varsayımlar |
| [03 CSP modeli](docs/03_csp_modeli.md) | Kısıtlar, model, örnek, geri izlemeli çözücü |
| [04 Olasılık yöntemi](docs/04_olasilik_yontemi.md) | Olasılık tanımı, Monte Carlo, elle hesaplanan örnekler, olasılıksal ajan |
| [05 Değerlendirme](docs/05_degerlendirme_metrikleri.md) | Deney protokolü ve metrikler |
| [06 Rapor taslağı](docs/06_rapor_taslagi.md) | Problem tanımı, ilgili çalışmalar, baseline sonuçları, olasılıksal ajan |
| [07 Mimari ve kullanım](docs/07_mimari_ve_kullanim.md) | Modüller, ajan arayüzü, kayıt formatı, demo |

## Sunum ve öneri belgeleri

| Dosya | İçerik |
|---|---|
| [Amiral_Batti_Ajani_Proje_Onerisi.pdf](Amiral_Batti_Ajani_Proje_Onerisi.pdf) | Proje önerisi |
| [Amiral_Batti_Agenti_Tek_Sayfa.pdf](Amiral_Batti_Agenti_Tek_Sayfa.pdf) | Tek sayfalık özet |
| [Amiral_Batti_Ajani_Ara_Sunum_v2.pdf](Amiral_Batti_Ajani_Ara_Sunum_v2.pdf) | Ara sunum |

## Kaynaklar

1. Stanford CS221 örnek projeleri: github.com/stanford-cs221/sample-projects
2. S. Benjamin, C. Jevning, *Go*, CS221 final raporu, 2013.
3. *Trip Planner Final Report*, CS221, 2013.
4. N. Berry, "Battleship", DataGenetics, 2011.
5. S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4. baskı, 2020.
