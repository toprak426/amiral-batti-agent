# Baseline sonuçları

- Tarih: 2026-11-10 01:06
- Oyun sayısı: tahta başına 1000 (bütün ajanlar aynı tahtalarda), taban tohum 2026
- Python 3.13.5 / Windows; toplam süre 3.0 sn
- Komut: `python experiments/run_baselines.py`

## Atış sayısı (oyunu bitirmek için)

Ana ölçüt: oyunu bitirmek için gereken atış sayısı (düşük daha iyi). GA: ortalamanın %95 güven aralığı. ms/atış: atış başına ortalama karar süresi.

| Tahta | Ajan | Oyun | Ortalama ± %95 GA | Std | Medyan | Min | %10 | %90 | Maks | ms/atış |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6x6 | Rastgele ajan (alt sınır) | 1000 | 32.26 ± 0.23 | 3.65 | 33 | 15 | 27 | 36 | 36 | 0.0004 |
| 6x6 | Hunt-target (klasik, DataGenetics) | 1000 | 23.96 ± 0.33 | 5.40 | 24 | 10 | 17 | 31 | 36 | 0.0004 |
| 6x6 | Hunt-target + dama deseni (klasik) | 1000 | 22.21 ± 0.25 | 4.05 | 23 | 9 | 16 | 27 | 32 | 0.0004 |
| 6x6 | Hunt-target + dama deseni + batan gemi bilgisi | 1000 | 20.22 ± 0.24 | 3.83 | 21 | 9 | 15 | 25 | 29 | 0.0004 |
| 8x8 | Rastgele ajan (alt sınır) | 1000 | 59.98 ± 0.26 | 4.15 | 61 | 39 | 54 | 64 | 64 | 0.0003 |
| 8x8 | Hunt-target (klasik, DataGenetics) | 1000 | 42.23 ± 0.53 | 8.61 | 42 | 19 | 31 | 54 | 63 | 0.0004 |
| 8x8 | Hunt-target + dama deseni (klasik) | 1000 | 39.73 ± 0.39 | 6.31 | 41 | 19 | 30 | 47 | 53 | 0.0004 |
| 8x8 | Hunt-target + dama deseni + batan gemi bilgisi | 1000 | 35.48 ± 0.36 | 5.79 | 36 | 13 | 28 | 42 | 49 | 0.0003 |
| 10x10 | Rastgele ajan (alt sınır) | 1000 | 95.27 ± 0.30 | 4.81 | 97 | 68 | 89 | 100 | 100 | 0.0003 |
| 10x10 | Hunt-target (klasik, DataGenetics) | 1000 | 66.17 ± 0.79 | 12.68 | 66 | 32 | 49 | 83 | 100 | 0.0004 |
| 10x10 | Hunt-target + dama deseni (klasik) | 1000 | 60.53 ± 0.54 | 8.77 | 62 | 29 | 48 | 71 | 78 | 0.0004 |
| 10x10 | Hunt-target + dama deseni + batan gemi bilgisi | 1000 | 53.73 ± 0.53 | 8.57 | 55 | 26 | 41 | 64 | 71 | 0.0003 |

## İkili karşılaştırmalar

Kazanma oranı: iki ajan ayrı tahtalarda aynı anda oynar, daha az atışta bitiren kazanır (eşitlik yarım galibiyet; bütün oyun çiftleri üzerinden). 'Aynı tahtada A daha iyi': aynı tahtada A'nın B'den daha az atış yaptığı oyunların oranı.

| Tahta | A | B | A'nın kazanma oranı | Aynı tahtada A daha iyi | Eşit | A'nın ortalama tasarrufu (atış) |
|---|---|---|---:|---:|---:|---:|
| 6x6 | random | hunt_target | 0.104 | 0.085 | 0.026 | -8.29 |
| 6x6 | random | hunt_target_parity | 0.040 | 0.032 | 0.013 | -10.04 |
| 6x6 | random | hunt_target_plus | 0.018 | 0.009 | 0.008 | -12.04 |
| 6x6 | hunt_target | hunt_target_parity | 0.402 | 0.345 | 0.084 | -1.75 |
| 6x6 | hunt_target | hunt_target_plus | 0.293 | 0.244 | 0.062 | -3.75 |
| 6x6 | hunt_target_parity | hunt_target_plus | 0.357 | 0.300 | 0.081 | -1.99 |
| 8x8 | random | hunt_target | 0.031 | 0.029 | 0.002 | -17.76 |
| 8x8 | random | hunt_target_parity | 0.005 | 0.005 | 0.004 | -20.25 |
| 8x8 | random | hunt_target_plus | 0.001 | 0.001 | 0.000 | -24.50 |
| 8x8 | hunt_target | hunt_target_parity | 0.416 | 0.368 | 0.049 | -2.49 |
| 8x8 | hunt_target | hunt_target_plus | 0.268 | 0.225 | 0.024 | -6.74 |
| 8x8 | hunt_target_parity | hunt_target_plus | 0.304 | 0.245 | 0.049 | -4.25 |
| 10x10 | random | hunt_target | 0.014 | 0.014 | 0.001 | -29.09 |
| 10x10 | random | hunt_target_parity | 0.001 | 0.000 | 0.000 | -34.73 |
| 10x10 | random | hunt_target_plus | 0.000 | 0.000 | 0.000 | -41.53 |
| 10x10 | hunt_target | hunt_target_parity | 0.367 | 0.325 | 0.036 | -5.64 |
| 10x10 | hunt_target | hunt_target_plus | 0.216 | 0.176 | 0.029 | -12.44 |
| 10x10 | hunt_target_parity | hunt_target_plus | 0.289 | 0.252 | 0.027 | -6.80 |
