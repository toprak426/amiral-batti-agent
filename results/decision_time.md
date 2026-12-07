# Karar süresi (tek süreç)

Sorumlu: Recep Eray Genç (11. hafta). Ana deneyin ilk 100 tahtası, tek süreç, Python 3.13.5 / Windows. Komut: `python experiments/decision_time.py`

| Tahta | Ajan | ms/atış (ortalama) | Oyun başına toplam (sn, medyan) | En uzun tek karar (ms) |
|---|---|---:|---:|---:|
| 6x6 | Hunt-target + dama deseni + batan gemi bilgisi | 0.0003 | 0.0000 | 0.0018 |
| 6x6 | Olasılıksal ajan (CSP + hücre olasılığı) | 13.59 | 0.24 | 126.32 |
| 6x6 | Oracle (üst sınır: ilk isabette gemi açıklanır) | 9.66 | 0.17 | 102.18 |
| 8x8 | Hunt-target + dama deseni + batan gemi bilgisi | 0.0003 | 0.0000 | 0.0093 |
| 8x8 | Olasılıksal ajan (CSP + hücre olasılığı) | 27.02 | 0.66 | 479.45 |
| 8x8 | Oracle (üst sınır: ilk isabette gemi açıklanır) | 23.37 | 0.57 | 472.83 |
| 10x10 | Hunt-target + dama deseni + batan gemi bilgisi | 0.0003 | 0.0000 | 0.0080 |
| 10x10 | Olasılıksal ajan (CSP + hücre olasılığı) | 20.33 | 0.65 | 525.77 |
| 10x10 | Oracle (üst sınır: ilk isabette gemi açıklanır) | 14.47 | 0.27 | 512.98 |

En uzun tek karar, boş tahta haritasının bir kez hesaplandığı ilk atışı da içerir (sonraki oyunlarda bu harita önbellekten gelir).
