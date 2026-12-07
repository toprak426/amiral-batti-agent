# Ana deney sonuçları

Sorumlu: Recep Eray Genç (11. hafta). Tablolar ve grafikler: Bertuğ Has (`experiments/plot_main_results.py`).

- Tarih: 2026-12-07 02:48
- Oyun sayısı: tahta başına 1000; bütün ajanlar aynı tahtalarda (taban tohum 2026)
- Python 3.13.5 / Windows; süre: 6x6 1.1 dk, 8x8 4.3 dk, 10x10 4.0 dk (paralel)
- Komut: `python experiments/run_main_experiment.py`

## 6x6

| Tahta | Ajan | Oyun | Ortalama ± %95 GA | Std | Medyan | Min | %10 | %90 | Maks | ms/atış |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6x6 | Rastgele ajan (alt sınır) | 1000 | 32.26 ± 0.23 | 3.65 | 33 | 15 | 27 | 36 | 36 | 0.0005 |
| 6x6 | Hunt-target (klasik, DataGenetics) | 1000 | 23.96 ± 0.33 | 5.40 | 24 | 10 | 17 | 31 | 36 | 0.0007 |
| 6x6 | Hunt-target + dama deseni (klasik) | 1000 | 22.21 ± 0.25 | 4.05 | 23 | 9 | 16 | 27 | 32 | 0.0006 |
| 6x6 | Hunt-target + dama deseni + batan gemi bilgisi | 1000 | 20.22 ± 0.24 | 3.83 | 21 | 9 | 15 | 25 | 29 | 0.0005 |
| 6x6 | Olasılıksal ajan (CSP + hücre olasılığı) | 1000 | 18.03 ± 0.23 | 3.74 | 18 | 7 | 13 | 23 | 27 | 30.6746 |
| 6x6 | Oracle (üst sınır: ilk isabette gemi açıklanır) | 1000 | 16.54 ± 0.25 | 4.08 | 16 | 7 | 11 | 22 | 27 | 21.7314 |

- **Olasılıksal ajan**, en güçlü baseline'dan (Hunt-target + dama deseni + batan gemi bilgisi) ortalamada **2.19 atış (%10.8)** daha az atış yapıyor; aynı tahtada oyunların %63.6'inde daha iyi, %6.6'inde eşit, %29.8'inde daha kötü.
- **Oracle'a uzaklık:** olasılıksal ajan, en güçlü baseline ile oracle arasındaki farkın **%60**'ini, rastgele ajan ile oracle arasındaki farkın %91'ini kapatıyor (oracle: 16.54 atış).
- **Yöntem kullanımı** (ilk 200 oyun, olasılıksal ajan): kararların %100.0'i tam sayım, %0.0'i Monte Carlo, %0.00'i yaklaşık yöntem.

**Maç kazanma oranları** (satırdaki ajanın sütundaki ajana karşı; rövanşlı maçlar, 1000 maç; ilk başlayanın kazanma oranı olasılıksal ajan - en güçlü baseline maçlarında %55.1):

| | Rastgele ajan | Hunt-target | Hunt-target + dama deseni | Hunt-target + dama deseni + batan gemi bilgisi | Olasılıksal ajan | Oracle |
|---|---:|---:|---:|---:|---:|---:|
| Rastgele ajan | – | 0.11 | 0.05 | 0.02 | 0.00 | 0.00 |
| Hunt-target | 0.89 | – | 0.41 | 0.31 | 0.20 | 0.14 |
| Hunt-target + dama deseni | 0.95 | 0.59 | – | 0.34 | 0.23 | 0.16 |
| Hunt-target + dama deseni + batan gemi bilgisi | 0.98 | 0.69 | 0.66 | – | 0.35 | 0.27 |
| Olasılıksal ajan | 1.00 | 0.80 | 0.77 | 0.65 | – | 0.41 |
| Oracle | 1.00 | 0.86 | 0.84 | 0.73 | 0.59 | – |

## 8x8

| Tahta | Ajan | Oyun | Ortalama ± %95 GA | Std | Medyan | Min | %10 | %90 | Maks | ms/atış |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8x8 | Rastgele ajan (alt sınır) | 1000 | 59.98 ± 0.26 | 4.15 | 61 | 39 | 54 | 64 | 64 | 0.0005 |
| 8x8 | Hunt-target (klasik, DataGenetics) | 1000 | 42.23 ± 0.53 | 8.61 | 42 | 19 | 31 | 54 | 63 | 0.0006 |
| 8x8 | Hunt-target + dama deseni (klasik) | 1000 | 39.73 ± 0.39 | 6.31 | 41 | 19 | 30 | 47 | 53 | 0.0005 |
| 8x8 | Hunt-target + dama deseni + batan gemi bilgisi | 1000 | 35.48 ± 0.36 | 5.79 | 36 | 13 | 28 | 42 | 49 | 0.0005 |
| 8x8 | Olasılıksal ajan (CSP + hücre olasılığı) | 1000 | 29.36 ± 0.37 | 5.92 | 29 | 14 | 22 | 38 | 46 | 69.5860 |
| 8x8 | Oracle (üst sınır: ilk isabette gemi açıklanır) | 1000 | 27.36 ± 0.41 | 6.55 | 27 | 12 | 19 | 37 | 45 | 59.0761 |

- **Olasılıksal ajan**, en güçlü baseline'dan (Hunt-target + dama deseni + batan gemi bilgisi) ortalamada **6.12 atış (%17.3)** daha az atış yapıyor; aynı tahtada oyunların %74.2'inde daha iyi, %4.1'inde eşit, %21.7'inde daha kötü.
- **Oracle'a uzaklık:** olasılıksal ajan, en güçlü baseline ile oracle arasındaki farkın **%75**'ini, rastgele ajan ile oracle arasındaki farkın %94'ini kapatıyor (oracle: 27.36 atış).
- **Yöntem kullanımı** (ilk 200 oyun, olasılıksal ajan): kararların %71.8'i tam sayım, %28.2'i Monte Carlo, %0.00'i yaklaşık yöntem.

**Maç kazanma oranları** (satırdaki ajanın sütundaki ajana karşı; rövanşlı maçlar, 1000 maç; ilk başlayanın kazanma oranı olasılıksal ajan - en güçlü baseline maçlarında %52.4):

| | Rastgele ajan | Hunt-target | Hunt-target + dama deseni | Hunt-target + dama deseni + batan gemi bilgisi | Olasılıksal ajan | Oracle |
|---|---:|---:|---:|---:|---:|---:|
| Rastgele ajan | – | 0.04 | 0.01 | 0.00 | 0.00 | 0.00 |
| Hunt-target | 0.96 | – | 0.42 | 0.27 | 0.12 | 0.09 |
| Hunt-target + dama deseni | 0.99 | 0.58 | – | 0.29 | 0.12 | 0.10 |
| Hunt-target + dama deseni + batan gemi bilgisi | 1.00 | 0.73 | 0.71 | – | 0.23 | 0.16 |
| Olasılıksal ajan | 1.00 | 0.88 | 0.88 | 0.77 | – | 0.39 |
| Oracle | 1.00 | 0.91 | 0.90 | 0.84 | 0.61 | – |

## 10x10

| Tahta | Ajan | Oyun | Ortalama ± %95 GA | Std | Medyan | Min | %10 | %90 | Maks | ms/atış |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10x10 | Rastgele ajan (alt sınır) | 1000 | 95.27 ± 0.30 | 4.81 | 97 | 68 | 89 | 100 | 100 | 0.0005 |
| 10x10 | Hunt-target (klasik, DataGenetics) | 1000 | 66.17 ± 0.79 | 12.68 | 66 | 32 | 49 | 83 | 100 | 0.0006 |
| 10x10 | Hunt-target + dama deseni (klasik) | 1000 | 60.53 ± 0.54 | 8.77 | 62 | 29 | 48 | 71 | 78 | 0.0005 |
| 10x10 | Hunt-target + dama deseni + batan gemi bilgisi | 1000 | 53.73 ± 0.53 | 8.57 | 55 | 26 | 41 | 64 | 71 | 0.0005 |
| 10x10 | Olasılıksal ajan (CSP + hücre olasılığı) | 1000 | 45.38 ± 0.58 | 9.35 | 45 | 25 | 34 | 59 | 72 | 45.7301 |
| 10x10 | Oracle (üst sınır: ilk isabette gemi açıklanır) | 1000 | 42.48 ± 0.60 | 9.70 | 42 | 18 | 30 | 56.1 | 69 | 30.5531 |

- **Olasılıksal ajan**, en güçlü baseline'dan (Hunt-target + dama deseni + batan gemi bilgisi) ortalamada **8.35 atış (%15.5)** daha az atış yapıyor; aynı tahtada oyunların %73.2'inde daha iyi, %2.7'inde eşit, %24.1'inde daha kötü.
- **Oracle'a uzaklık:** olasılıksal ajan, en güçlü baseline ile oracle arasındaki farkın **%74**'ini, rastgele ajan ile oracle arasındaki farkın %95'ini kapatıyor (oracle: 42.48 atış).
- **Yöntem kullanımı** (ilk 200 oyun, olasılıksal ajan): kararların %55.5'i tam sayım, %44.4'i Monte Carlo, %0.03'i yaklaşık yöntem.

**Maç kazanma oranları** (satırdaki ajanın sütundaki ajana karşı; rövanşlı maçlar, 1000 maç; ilk başlayanın kazanma oranı olasılıksal ajan - en güçlü baseline maçlarında %50.2):

| | Rastgele ajan | Hunt-target | Hunt-target + dama deseni | Hunt-target + dama deseni + batan gemi bilgisi | Olasılıksal ajan | Oracle |
|---|---:|---:|---:|---:|---:|---:|
| Rastgele ajan | – | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 |
| Hunt-target | 0.99 | – | 0.36 | 0.23 | 0.09 | 0.07 |
| Hunt-target + dama deseni | 1.00 | 0.64 | – | 0.27 | 0.11 | 0.10 |
| Hunt-target + dama deseni + batan gemi bilgisi | 1.00 | 0.77 | 0.73 | – | 0.26 | 0.19 |
| Olasılıksal ajan | 1.00 | 0.91 | 0.89 | 0.74 | – | 0.42 |
| Oracle | 1.00 | 0.93 | 0.90 | 0.81 | 0.58 | – |
