# Amiral Battı: Olasılıksal Gemi Bulma Ajanı

*Yapay Zekâ dersi projesi · Grup 2 · Emir Mutlu, Toprak Gürsoy, Furkan Aydın, Recep Eray Genç, Bertuğ Has*

Amiral Battı'da rakip gemilerini **en az atışla** bulan bir yapay zekâ ajanı. Ajan her atıştan sonra
ıskalama, isabet ve batan gemi bilgilerinden **gözlemlerle çelişmeyen bütün gemi yerleşimlerini**
kısıt tatmini (CSP) ile çıkarır, her hücrenin gemi içerme olasılığını hesaplar ve en olası hücreye
ateş eder. Rastgele ve hunt-target ajanlarıyla 6×6, 8×8 ve 10×10 tahtalarda karşılaştırılır.
Proje, Stanford CS221 Go ve Trip Planner örnek projelerinden esinlenmiştir. Makine öğrenmesi yoktur;
ajan arama, kısıt tatmini ve olasılıksal çıkarımla karar verir.

> **Durum:** görev planının 6.–11. haftaları tamamlandı: oyun ortamı, baseline ajanlar, CSP modeli ve
> geri izlemeli çözücü, **olasılıksal ajan** (tam sayım + düzgün Monte Carlo örnekleme), **oracle**,
> iki ajanın yarıştığı maç modu, bütün ajanların 3 tahtada 1.000'er oyunluk **ana deneyi** ve
> ajana karşı oynanabilen demo. Ana deneyden sonra Monte Carlo örnekleyicisi yenilendi, ajan DataGenetics'in
> yöntemiyle aynı ortamda karşılaştırıldı ve deneyler yeniden çalıştırıldı ([docs/04 §7](docs/04_olasilik_yontemi.md)).
> Sıradaki iş rapor ve demo videosu (12. hafta), ardından sunum (13.–14. hafta). Ayrıntı ve görev
> eşlemesi: [docs/00_ilerleme_ozeti.md](docs/00_ilerleme_ozeti.md)

## Hızlı başlangıç

```bash
python -m venv .venv
.venv\Scripts\activate                 # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python -m pytest                       # 191 test (~2–3 dk)
streamlit run app/streamlit_app.py     # demo: canlı oyun, ajana karşı oyna, iki ajan yarışı
```

Komut satırı:

```bash
python -m amiral_batti play --config 10x10 --agent probabilistic --board-seed 7 --steps
python -m amiral_batti play --config 10x10 --agent oracle --board-seed 7 --steps
python -m amiral_batti csp --config 6x6 --hit D4 --miss C4 D3            # CSP + olasılık haritası
python -m amiral_batti match --config 10x10 --a probabilistic --b hunt_target_plus --seed 3
python -m amiral_batti replay results/sample_games/10x10_probabilistic_oyun0000.json --all
```

Deneyler ve grafikler (çok çekirdekli makinede paralel çalışır):

```bash
python experiments/run_main_experiment.py      # ANA DENEY: 6 ajan x 3 tahta x 1.000 oyun -> results/main_*
python experiments/plot_main_results.py        # results/figures/ana_*.png
python experiments/analyze_hard_boards.py      # en çok zorlanılan tahtalar -> results/hard_boards.md
python experiments/sample_size_study.py        # Monte Carlo örnek sayısının etkisi
python experiments/compare_exact_vs_sampling.py  # 6x6'da Monte Carlo ile tam sayımın karşılaştırması
python experiments/compare_samplers.py         # Monte Carlo örnekleyicisi: eski ve yeni yöntem
python experiments/datagenetics_comparison.py  # DataGenetics olasılık yoğunluğu ile aynı ortamda
python experiments/search_rule_trials.py       # açgözlü kurala denenen iyileştirmeler (benimsenmedi)
python experiments/solver_timing.py            # çözücünün tahta boyutuna göre süresi
python experiments/run_baselines.py            # baseline'lar (6.–8. hafta)
python experiments/count_layouts.py            # tutarlı yerleşim sayıları
```

## Sonuçlar

Ana deney: oyunu bitirmek için ortalama atış (1.000 oyun, bütün ajanlar aynı tahtalarda; düşük daha iyi):

| Tahta | Rastgele | Hunt-target (klasik) | + dama deseni | + dama + batan gemi | **Olasılıksal ajan** | Oracle (üst sınır) |
|---|---:|---:|---:|---:|---:|---:|
| 6×6 (3, 2, 2) | 32,3 | 24,0 | 22,2 | 20,2 | **18,0** | 16,5 |
| 8×8 (4, 3, 3, 2) | 60,0 | 42,2 | 39,7 | 35,5 | **29,1** | 27,4 |
| 10×10 (5, 4, 3, 3, 2) | 95,3 | 66,2 | 60,5 | 53,7 | **45,0** | 42,5 |

- Olasılıksal ajan en güçlü baseline'dan 6×6'da %10,8, 8×8'de %18,1, 10×10'da %16,2 daha az atış
  yapıyor; en güçlü baseline ile oracle arasındaki farkın %60 / %79 / %78'ini kapatıyor.
- Maçlarda (iki ajan ayrı tahtalarda sırayla, rövanşlı) en güçlü baseline'ı %65 / %78 / %75 oranında yeniyor.
- 10×10'da rastgele ajanın medyanı 97; DataGenetics analiziyle aynı. Boş tahtada tutarlı yerleşim
  sayısı 6×6'da 56.824, 8×8'de 19.999.324, 10×10'da ≈ 15 milyar; bu yüzden büyük tahtada Monte Carlo.
- DataGenetics'in olasılık yoğunluğu yöntemi (gemiler ayrı sayılır) aynı tahtalarda oynatıldığında atış
  sayısı ajanımızla neredeyse aynı: 10×10'da 44,87'ye karşı 44,92, yalnızca 8×8'de ajanımız 0,3 atış
  iyi. Ajanımızın farkı olasılıkların doğruluğunda ([docs/04 §7](docs/04_olasilik_yontemi.md)).

Ayrıntı: [docs/08_ana_deney_sonuclari.md](docs/08_ana_deney_sonuclari.md) ·
tablolar: [results/main_summary.md](results/main_summary.md)

![Ortalama atış](results/figures/ana_ortalama_atis.png)

## Klasör yapısı

```
amiral_batti/        Python paketi (yalnızca standart kütüphane)
  board.py config.py observation.py game.py generator.py
  agents/            ortak ajan arayüzü; rastgele, hunt-target, olasılıksal ajan, oracle
  csp/               CSP modeli ve geri izlemeli çözücü
  sampling.py        tutarlı yerleşimlerden düzgün Monte Carlo örnekleme
  probability.py     hücre olasılıkları
  match.py           iki ajanın sırayla yarıştığı maç modu
  recording.py       oyun kaydı ve tekrar oynatma
  experiment.py      deney altyapısı (paralel), metrikler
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
| [08 Ana deney sonuçları](docs/08_ana_deney_sonuclari.md) | 6 ajan x 3 tahta x 1.000 oyun, oracle'a uzaklık, kazanma oranları, zor tahtalar |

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
