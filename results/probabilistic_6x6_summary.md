# Olasılıksal ajan sonuçları (6x6)

- Tarih: 2026-12-03 19:48
- Oyun sayısı: 1000 (bütün ajanlar aynı tahtalarda; `run_baselines.py` ile aynı tahtalar), taban tohum 2026
- Python 3.13.18 / Linux; toplam süre 160.7 sn
- Komut: `python experiments/run_probabilistic.py`

## Atış sayısı (oyunu bitirmek için)

Düşük daha iyi. GA: ortalamanın %95 güven aralığı. ms/atış: atış başına ortalama karar süresi.

| Tahta | Ajan | Oyun | Ortalama ± %95 GA | Std | Medyan | Min | %10 | %90 | Maks | ms/atış |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6x6 | Rastgele ajan (alt sınır) | 1000 | 32.26 ± 0.23 | 3.65 | 33 | 15 | 27 | 36 | 36 | 0.0002 |
| 6x6 | Hunt-target (klasik, DataGenetics) | 1000 | 23.96 ± 0.33 | 5.40 | 24 | 10 | 17 | 31 | 36 | 0.0002 |
| 6x6 | Hunt-target + dama deseni (klasik) | 1000 | 22.21 ± 0.25 | 4.05 | 23 | 9 | 16 | 27 | 32 | 0.0002 |
| 6x6 | Hunt-target + dama deseni + batan gemi bilgisi | 1000 | 20.22 ± 0.24 | 3.83 | 21 | 9 | 15 | 25 | 29 | 0.0002 |
| 6x6 | Olasılıksal ajan (CSP + hücre olasılığı) | 1000 | 18.03 ± 0.23 | 3.74 | 18 | 7 | 13 | 23 | 27 | 8.8684 |

Olasılıksal ajan, en güçlü baseline'a (Hunt-target + dama deseni + batan gemi bilgisi) göre ortalamada **%10.8**, rastgele ajana göre **%44.1** daha az atış yapıyor.

## Olasılıksal ajanın ikili karşılaştırmaları

Kazanma oranı: iki ajan ayrı tahtalarda aynı anda oynar, daha az atışta bitiren kazanır (eşitlik yarım galibiyet). 'Aynı tahtada daha iyi / eşit / daha kötü': aynı tahtada oynanan oyunların oranları. Ortalama tasarruf: aynı tahtada rakibe göre ortalama kaç atış daha az.

| Rakip | Olasılıksal ajanın kazanma oranı | Aynı tahtada daha iyi | Eşit | Daha kötü | Ortalama tasarruf (atış) |
|---|---:|---:|---:|---:|---:|
| Rastgele ajan (alt sınır) | 0.993 | 0.991 | 0.001 | 0.008 | 14.23 |
| Hunt-target (klasik, DataGenetics) | 0.808 | 0.781 | 0.047 | 0.172 | 5.94 |
| Hunt-target + dama deseni (klasik) | 0.775 | 0.743 | 0.053 | 0.204 | 4.18 |
| Hunt-target + dama deseni + batan gemi bilgisi | 0.658 | 0.636 | 0.066 | 0.298 | 2.19 |
