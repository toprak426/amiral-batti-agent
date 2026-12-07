# Olasılıksal ajan sonuçları (8x8)

> **Ön sonuç.** Yalnızca 100 oyun. Olasılıksal ajan oyunun başında tam sayım yerine geçici yaklaşık
> yöntemi (bağımsız gemi yoğunluğu) kullanır; tam sayıma yerleşim sayısı azalınca geçer. Resmî
> karşılaştırma Monte Carlo eklendikten sonra (11. hafta) 1.000 oyunla yapılacaktır.

- Tarih: 2026-12-03 19:57
- Oyun sayısı: 100 (bütün ajanlar aynı tahtalarda; `run_baselines.py` ile aynı tahtalar), taban tohum 2026
- Python 3.13.18 / Linux; toplam süre 523.5 sn
- Komut: `python experiments/run_probabilistic.py --games 100 --configs 8x8`

## Atış sayısı (oyunu bitirmek için)

Düşük daha iyi. GA: ortalamanın %95 güven aralığı. ms/atış: atış başına ortalama karar süresi.

| Tahta | Ajan | Oyun | Ortalama ± %95 GA | Std | Medyan | Min | %10 | %90 | Maks | ms/atış |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8x8 | Rastgele ajan (alt sınır) | 100 | 59.91 ± 0.79 | 4.04 | 61 | 48 | 54.9 | 64 | 64 | 0.0002 |
| 8x8 | Hunt-target (klasik, DataGenetics) | 100 | 42.62 ± 1.70 | 8.65 | 43 | 22 | 30.9 | 54.1 | 61 | 0.0002 |
| 8x8 | Hunt-target + dama deseni (klasik) | 100 | 39.45 ± 1.23 | 6.28 | 40.5 | 24 | 29.9 | 47.1 | 51 | 0.0002 |
| 8x8 | Hunt-target + dama deseni + batan gemi bilgisi | 100 | 35.31 ± 1.16 | 5.93 | 36 | 18 | 27.9 | 42 | 46 | 0.0002 |
| 8x8 | Olasılıksal ajan (CSP + hücre olasılığı) | 100 | 30.33 ± 1.25 | 6.38 | 30 | 17 | 22.9 | 39.1 | 44 | 172.5737 |

Olasılıksal ajan, en güçlü baseline'a (Hunt-target + dama deseni + batan gemi bilgisi) göre ortalamada **%14.1**, rastgele ajana göre **%49.4** daha az atış yapıyor.

## Olasılıksal ajanın ikili karşılaştırmaları

Kazanma oranı: iki ajan ayrı tahtalarda aynı anda oynar, daha az atışta bitiren kazanır (eşitlik yarım galibiyet). 'Aynı tahtada daha iyi / eşit / daha kötü': aynı tahtada oynanan oyunların oranları. Ortalama tasarruf: aynı tahtada rakibe göre ortalama kaç atış daha az.

| Rakip | Olasılıksal ajanın kazanma oranı | Aynı tahtada daha iyi | Eşit | Daha kötü | Ortalama tasarruf (atış) |
|---|---:|---:|---:|---:|---:|
| Rastgele ajan (alt sınır) | 1.000 | 1.000 | 0.000 | 0.000 | 29.58 |
| Hunt-target (klasik, DataGenetics) | 0.868 | 0.870 | 0.030 | 0.100 | 12.29 |
| Hunt-target + dama deseni (klasik) | 0.839 | 0.840 | 0.000 | 0.160 | 9.12 |
| Hunt-target + dama deseni + batan gemi bilgisi | 0.716 | 0.630 | 0.060 | 0.310 | 4.98 |
