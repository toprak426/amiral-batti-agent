# Karar süresi (tek süreç)

Sorumlu: Recep Eray Genç (11. hafta). Ana deneyin ilk 100 tahtası, tek süreç, Python 3.13.5 / Windows. Komut: `python experiments/decision_time.py`

| Tahta | Ajan | ms/atış (ortalama) | Oyun başına toplam (sn, medyan) | En uzun tek karar (ms) |
|---|---|---:|---:|---:|
| 6x6 | Hunt-target + dama deseni + batan gemi bilgisi | 0.0003 | 0.0000 | 0.0074 |
| 6x6 | Olasılıksal ajan (CSP + hücre olasılığı) | 13.39 | 0.24 | 125.83 |
| 6x6 | Oracle (üst sınır: ilk isabette gemi açıklanır) | 9.50 | 0.17 | 107.37 |
| 8x8 | Hunt-target + dama deseni + batan gemi bilgisi | 0.0003 | 0.0000 | 0.0022 |
| 8x8 | Olasılıksal ajan (CSP + hücre olasılığı) | 26.26 | 0.71 | 492.80 |
| 8x8 | Oracle (üst sınır: ilk isabette gemi açıklanır) | 23.18 | 0.58 | 483.74 |
| 10x10 | Hunt-target + dama deseni + batan gemi bilgisi | 0.0003 | 0.0000 | 0.0196 |
| 10x10 | Olasılıksal ajan (CSP + hücre olasılığı) | 17.07 | 0.49 | 507.78 |
| 10x10 | Oracle (üst sınır: ilk isabette gemi açıklanır) | 14.23 | 0.26 | 506.04 |

En uzun tek karar, boş tahta haritasının bir kez hesaplandığı ilk atışı da içerir (sonraki oyunlarda bu harita önbellekten gelir).
