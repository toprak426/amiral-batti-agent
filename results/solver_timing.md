# Çözücü süresi ve tahta boyutu

Sorumlu: Emir Mutlu (11. hafta). Boş tahta; 'sayım' = bütün tutarlı yerleşimlerin sayısı (`BacktrackingSolver.count`), 'listeleme' = hepsinin tek tek üretilmesi (olasılık hesabı bunu gerektirir), 'MC' = 1.000 düzgün örnekten olasılık haritası. Komut: `python experiments/solver_timing.py`

| Filo | Tahta | Tutarlı yerleşim | Sayım (sn) | Listeleme (sn) | MC, N=1.000 (ms) |
|---|---|---:|---:|---:|---:|
| 3, 2, 2 (6x6 filosu) | 4x4 | 1.600 | 0.001 | 0.003 | 4.3 |
| 3, 2, 2 (6x6 filosu) | 5x5 | 12.798 | 0.003 | 0.025 | 3.2 |
| 3, 2, 2 (6x6 filosu) | 6x6 | 56.824 | 0.010 | 0.106 | 2.7 |
| 3, 2, 2 (6x6 filosu) | 7x7 | 182.938 | 0.031 | 0.306 | 2.6 |
| 3, 2, 2 (6x6 filosu) | 8x8 | 480.384 | 0.080 | 0.811 | 2.4 |
| 3, 2, 2 (6x6 filosu) | 9x9 | 1.095.190 | 0.166 | 1.819 | 2.4 |
| 3, 2, 2 (6x6 filosu) | 10x10 | 2.249.848 | 0.320 | 3.688 | 2.5 |
| 4, 3, 3, 2 (8x8 filosu) | 5x5 | 46.240 | 0.007 | 0.076 | 10.3 |
| 4, 3, 3, 2 (8x8 filosu) | 6x6 | 633.432 | 0.063 | 1.059 | 6.2 |
| 4, 3, 3, 2 (8x8 filosu) | 7x7 | 4.364.200 | 0.350 | - | 4.8 |
| 4, 3, 3, 2 (8x8 filosu) | 8x8 | 19.999.324 | 1.455 | - | 4.1 |
| 4, 3, 3, 2 (8x8 filosu) | 9x9 | 70.365.360 | 4.811 | - | 3.8 |
| 5, 4, 3, 3, 2 (10x10 filosu) | 10x10 | ≈ 15.030.973.440 (tahmin) | ≈ 18 dk (tahmin) | - | 6.4 |

**Sonuç.** Tam sayımın süresi tahta büyüdükçe üstel artıyor (grafikte logaritmik eksende neredeyse düz çizgi). Monte Carlo'nun süresi ise tahta boyutundan neredeyse bağımsız: 10x10'da 1.000 örnek ~6 ms. Bu yüzden ajan küçük durumlarda tam sayım, büyük durumlarda örnekleme kullanır.
