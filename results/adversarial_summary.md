# Ek deney: zor rakip

Komut: `python experiments/adversarial_experiment.py --games 1000` · Tarih: 2026-12-08 14:48 · Süre: oyunlar `results/adversarial_games.csv` dosyasından okundu

Zor rakip her tahta için 100 düzgün aday yerleşim çeker ve gemi hücrelerinin olasılıksal ajanın **boş tahta haritasındaki** olasılıkları toplamı en düşük olanı seçer (`amiral_batti/generator.py`, `adversarial_placements`). Tohumlar ana deneyle aynıdır (`2026:10x10:i`); bütün ajanlar aynı 1.000 zor tahtada oynar. Düzgün tahtalardaki değerler ana deneyden ve DataGenetics karşılaştırmasından (ilk 1.000 tahta) alınmıştır.

## 1. Atış sayısı: düzgün ve zor rakip tahtaları

Ortalama ± %95 güven aralığı (medyan). *Fark*: zor rakip − düzgün (iki ayrı tahta kümesi; güven aralığı iki ortalamanın standart hatalarından).

| Tahta | Ajan | Düzgün | Zor rakip | Fark ± %95 GA | Değişim |
|---|---|---:|---:|---:|---:|
| 6×6 | Rastgele ajan (alt sınır) | 32,26 ± 0,23 (33) | 32,50 ± 0,22 (34) | +0,24 ± 0,32 | %+0,8 |
| 6×6 | Hunt-target + dama deseni + batan gemi bilgisi | 20,22 ± 0,24 (21) | 19,66 ± 0,22 (20) | −0,56 ± 0,33 | %−2,8 |
| 6×6 | Olasılıksal ajan (CSP + hücre olasılığı) | 18,03 ± 0,23 (18) | 22,11 ± 0,15 (22) | +4,08 ± 0,28 | %+22,6 |
| 6×6 | DataGenetics olasılık yoğunluğu (gemiler ayrı sayılır) | 17,95 ± 0,22 (18) | 21,76 ± 0,13 (22) | +3,81 ± 0,26 | %+21,3 |
| 8×8 | Rastgele ajan (alt sınır) | 59,98 ± 0,26 (61) | 59,94 ± 0,25 (61) | −0,05 ± 0,36 | %−0,1 |
| 8×8 | Hunt-target + dama deseni + batan gemi bilgisi | 35,48 ± 0,36 (36) | 34,42 ± 0,35 (35) | −1,06 ± 0,50 | %−3,0 |
| 8×8 | Olasılıksal ajan (CSP + hücre olasılığı) | 29,06 ± 0,37 (29) | 33,48 ± 0,30 (32) | +4,41 ± 0,47 | %+15,2 |
| 8×8 | DataGenetics olasılık yoğunluğu (gemiler ayrı sayılır) | 29,61 ± 0,38 (29) | 33,75 ± 0,32 (32) | +4,14 ± 0,49 | %+14,0 |
| 10×10 | Rastgele ajan (alt sınır) | 95,27 ± 0,30 (97) | 95,60 ± 0,30 (97) | +0,33 ± 0,43 | %+0,3 |
| 10×10 | Hunt-target + dama deseni + batan gemi bilgisi | 53,73 ± 0,53 (55) | 53,29 ± 0,50 (54) | −0,44 ± 0,73 | %−0,8 |
| 10×10 | Olasılıksal ajan (CSP + hücre olasılığı) | 45,01 ± 0,57 (44) | 49,50 ± 0,47 (49) | +4,49 ± 0,74 | %+10,0 |
| 10×10 | DataGenetics olasılık yoğunluğu (gemiler ayrı sayılır) | 44,82 ± 0,57 (44) | 49,60 ± 0,50 (49) | +4,78 ± 0,75 | %+10,7 |

## 2. Zor rakip tahtalarında olasılıksal ajan ve en güçlü baseline (eşleştirilmiş)

*Tasarruf*: en güçlü baseline − olasılıksal ajan (pozitif: olasılıksal ajan daha az atış). Düzgün tahtalardaki aynı değerler ana deneyden.

| Tahta | Düzgün: tasarruf | Zor rakip: tasarruf ± %95 GA | Zor rakip: olasılıksal daha iyi / eşit / kötü |
|---|---:|---:|---:|
| 6×6 | +2,19 atış | −2,44 ± 0,27 atış | %26,5 / %8,2 / %65,3 |
| 8×8 | +6,42 atış | +0,95 ± 0,46 atış | %57,0 / %4,9 / %38,1 |
| 10×10 | +8,73 atış | +3,79 ± 0,69 atış | %62,7 / %3,2 / %34,1 |

## 3. Tahtaların özellikleri

Tahta başına ortalama. *Hücre olasılığı*: gemi hücrelerinin boş tahta haritasındaki ortalama olasılığı (düşük = ajan bu hücrelere geç bakar).

| Tahta | Üretim | Hücre olasılığı | Kenardaki gemi hücresi | Bütünüyle kenardaki gemi | Birbirine değen gemi çifti |
|---|---|---:|---:|---:|---:|
| 6×6 | düzgün | 0,201 | 3,34 | 1,07 | 0,72 |
| 6×6 | zor rakip | 0,162 | 6,73 | 2,77 | 0,36 |
| 8×8 | düzgün | 0,195 | 4,34 | 1,11 | 1,09 |
| 8×8 | zor rakip | 0,161 | 9,32 | 2,77 | 0,73 |
| 10×10 | düzgün | 0,176 | 5,04 | 1,16 | 1,37 |
| 10×10 | zor rakip | 0,150 | 11,12 | 2,82 | 0,99 |

## 4. Ayrıntılı özet (zor rakip tahtaları)

| Tahta | Ajan | Oyun | Ortalama ± %95 GA | Std | Medyan | Min | %10 | %90 | Maks | ms/atış |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6x6_adversarial | Rastgele ajan (alt sınır) | 1000 | 32.50 ± 0.22 | 3.59 | 34 | 17 | 27 | 36 | 36 | 0.0002 |
| 6x6_adversarial | Hunt-target + dama deseni + batan gemi bilgisi | 1000 | 19.66 ± 0.22 | 3.60 | 20 | 7 | 15 | 24 | 28 | 0.0002 |
| 6x6_adversarial | Olasılıksal ajan (CSP + hücre olasılığı) | 1000 | 22.11 ± 0.15 | 2.47 | 22 | 13 | 19 | 25 | 28 | 10.6599 |
| 6x6_adversarial | DataGenetics olasılık yoğunluğu (gemiler ayrı sayılır) | 1000 | 21.76 ± 0.13 | 2.15 | 22 | 15 | 19 | 24 | 27 | 0.1183 |
| 8x8_adversarial | Rastgele ajan (alt sınır) | 1000 | 59.94 ± 0.25 | 4.05 | 61 | 41 | 54 | 64 | 64 | 0.0002 |
| 8x8_adversarial | Hunt-target + dama deseni + batan gemi bilgisi | 1000 | 34.42 ± 0.35 | 5.60 | 35 | 16 | 26 | 41 | 46 | 0.0002 |
| 8x8_adversarial | Olasılıksal ajan (CSP + hücre olasılığı) | 1000 | 33.48 ± 0.30 | 4.84 | 32 | 22 | 28 | 41 | 48 | 10.2583 |
| 8x8_adversarial | DataGenetics olasılık yoğunluğu (gemiler ayrı sayılır) | 1000 | 33.75 ± 0.32 | 5.09 | 32 | 21 | 28 | 42 | 47 | 0.2323 |
| 10x10_adversarial | Rastgele ajan (alt sınır) | 1000 | 95.60 ± 0.30 | 4.92 | 97 | 68 | 89 | 100 | 100 | 0.0002 |
| 10x10_adversarial | Hunt-target + dama deseni + batan gemi bilgisi | 1000 | 53.29 ± 0.50 | 8.03 | 54 | 26 | 42 | 63 | 70 | 0.0002 |
| 10x10_adversarial | Olasılıksal ajan (CSP + hücre olasılığı) | 1000 | 49.50 ± 0.47 | 7.64 | 49 | 31 | 40 | 61 | 70 | 14.0309 |
| 10x10_adversarial | DataGenetics olasılık yoğunluğu (gemiler ayrı sayılır) | 1000 | 49.60 ± 0.50 | 8.01 | 49 | 33 | 40 | 61 | 72 | 0.4068 |

*ms/atış, oyunlar paralel işçilerle oynatılırken ölçüldü.*
