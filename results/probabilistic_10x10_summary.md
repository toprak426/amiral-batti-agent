# Olasılıksal ajan sonuçları (10x10)

> **Ön sonuç.** Yalnızca 100 oyun. Olasılıksal ajan oyunun başında tam sayım yerine geçici yaklaşık
> yöntemi (bağımsız gemi yoğunluğu) kullanır; tam sayıma yerleşim sayısı azalınca geçer. Resmî
> karşılaştırma Monte Carlo eklendikten sonra (11. hafta) 1.000 oyunla yapılacaktır.

- Tarih: 2026-12-03 20:03
- Oyun sayısı: 100 (bütün ajanlar aynı tahtalarda; `run_baselines.py` ile aynı tahtalar), taban tohum 2026
- Python 3.13.18 / Linux; toplam süre 371.8 sn
- Komut: `python experiments/run_probabilistic.py --games 100 --configs 10x10`

## Atış sayısı (oyunu bitirmek için)

Düşük daha iyi. GA: ortalamanın %95 güven aralığı. ms/atış: atış başına ortalama karar süresi.

| Tahta | Ajan | Oyun | Ortalama ± %95 GA | Std | Medyan | Min | %10 | %90 | Maks | ms/atış |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10x10 | Rastgele ajan (alt sınır) | 100 | 95.32 ± 0.91 | 4.63 | 97 | 79 | 88.9 | 100 | 100 | 0.0002 |
| 10x10 | Hunt-target (klasik, DataGenetics) | 100 | 68.18 ± 2.50 | 12.75 | 70 | 35 | 51 | 83.1 | 96 | 0.0002 |
| 10x10 | Hunt-target + dama deseni (klasik) | 100 | 60.72 ± 1.84 | 9.39 | 62 | 31 | 46.9 | 72.1 | 76 | 0.0002 |
| 10x10 | Hunt-target + dama deseni + batan gemi bilgisi | 100 | 51.98 ± 1.72 | 8.79 | 53 | 28 | 39.9 | 61.1 | 69 | 0.0002 |
| 10x10 | Olasılıksal ajan (CSP + hücre olasılığı) | 100 | 45.78 ± 1.61 | 8.21 | 45 | 28 | 36.9 | 57.1 | 67 | 81.1821 |

Olasılıksal ajan, en güçlü baseline'a (Hunt-target + dama deseni + batan gemi bilgisi) göre ortalamada **%11.9**, rastgele ajana göre **%52.0** daha az atış yapıyor.

## Olasılıksal ajanın ikili karşılaştırmaları

Kazanma oranı: iki ajan ayrı tahtalarda aynı anda oynar, daha az atışta bitiren kazanır (eşitlik yarım galibiyet). 'Aynı tahtada daha iyi / eşit / daha kötü': aynı tahtada oynanan oyunların oranları. Ortalama tasarruf: aynı tahtada rakibe göre ortalama kaç atış daha az.

| Rakip | Olasılıksal ajanın kazanma oranı | Aynı tahtada daha iyi | Eşit | Daha kötü | Ortalama tasarruf (atış) |
|---|---:|---:|---:|---:|---:|
| Rastgele ajan (alt sınır) | 1.000 | 1.000 | 0.000 | 0.000 | 49.54 |
| Hunt-target (klasik, DataGenetics) | 0.925 | 0.900 | 0.010 | 0.090 | 22.40 |
| Hunt-target + dama deseni (klasik) | 0.877 | 0.880 | 0.000 | 0.120 | 14.94 |
| Hunt-target + dama deseni + batan gemi bilgisi | 0.710 | 0.670 | 0.030 | 0.300 | 6.20 |
