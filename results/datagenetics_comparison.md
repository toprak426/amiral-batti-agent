# Olasılıksal ajan ve DataGenetics olasılık yoğunluğu (aynı ortamda)

Sorumlu: Emir Mutlu. Komut: `python experiments/datagenetics_comparison.py --games 3000` · Tarih: 2026-12-07 05:00 · Süre: oyunlar `results/datagenetics_games.csv` dosyasından okundu, karar uyumu 1.2 dk

## 1. Atış sayısı

Her ayarda iki ajan **aynı 3.000 tahtada** oynar (eşleştirilmiş; taban tohum 2026, ilk 1.000 düzgün tahta ana deneyle aynı). **Fark** = DataGenetics − olasılıksal ajan (pozitif: olasılıksal ajan daha az atış yapıyor); %95 güven aralığı eşleştirilmiş farkların standart hatasından. *Sıralı* tahtalarda gemiler büyükten küçüğe, o an boş kalan konumlardan birine konur (düzgün değil; gemiler ortaya kayar).

| Tahta | Üretim | Olasılıksal ajan: ortalama (medyan) | DataGenetics: ortalama (medyan) | Fark ± %95 GA | Anlamlı mı? | Olasılıksal daha iyi / eşit / kötü |
|---|---|---:|---:|---:|---|---:|
| 6×6 | düzgün | 18,02 (18) | 17,98 (18) | −0,03 ± 0,15 | hayır | %45,0 / %10,3 / %44,8 |
| 8×8 | düzgün | 29,24 (29) | 29,55 (29) | +0,32 ± 0,26 | evet | %48,2 / %7,6 / %44,3 |
| 10×10 | düzgün | 44,92 (44) | 44,87 (44) | −0,05 ± 0,40 | hayır | %47,9 / %4,3 / %47,7 |
| 10×10 | sıralı | 44,45 (44) | 44,81 (44) | +0,36 ± 0,41 | hayır | %49,2 / %3,9 / %46,9 |

DataGenetics'in makalede 10×10 için bildirdiği değer: medyan 42 atış (kendi tahta üretimiyle).

## 2. Karar uyumu (tam sayımın yapılabildiği turlar)

Olasılıksal ajanın ana deney tahtalarındaki ilk oyunlarında, tam sayımla karar verilen bütün turlarda (büyük tahtalarda oyunun sonları). *Aynı karar*: DataGenetics yoğunluğunun en yüksek hücrelerinden rastgele seçilen hücrenin, tam olasılığın en olası hücrelerinden biri olma olasılığı. *Olasılık kaybı*: seçilen hücrenin tam olasılığının en iyi hücreninkinden ortalama ne kadar düşük olduğu. Monte Carlo örneklemenin aynı ölçütleri: `results/sampling_vs_exact.md`.

| Tahta | Oyun | Tur | Aynı karar | Arama / hedef turlarında | Olasılık kaybı | Seçim en iyi değilken kayıp |
|---|---:|---:|---:|---:|---:|---:|
| 6×6 | 40 | 749 | %80,8 | %80,4 / %81,5 | 0,0042 | 0,022 |
| 8×8 | 30 | 663 | %81,3 | %78,2 / %86,8 | 0,0027 | 0,014 |
| 10×10 | 30 | 791 | %77,6 | %73,2 / %89,3 | 0,0023 | 0,010 |

Ayrı sayım, gemilerin birbirini dışlamasını hesaba katmadığı için olasılıkları doğru ölçeklemez; ama hücrelerin sırasını büyük ölçüde korur. Açgözlü kural yalnızca en yüksek hücreye baktığından iki yöntemin atış sayıları birbirine çok yakındır.

## 3. Ayrıntılı özet

| Tahta | Ajan | Oyun | Ortalama ± %95 GA | Std | Medyan | Min | %10 | %90 | Maks | ms/atış |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6x6 | Olasılıksal ajan (CSP + hücre olasılığı) | 3000 | 18.02 ± 0.13 | 3.71 | 18 | 7 | 13 | 23 | 27 | 29.1152 |
| 6x6 | DataGenetics olasılık yoğunluğu (gemiler ayrı sayılır) | 3000 | 17.98 ± 0.13 | 3.73 | 18 | 7 | 13 | 23 | 27 | 0.3383 |
| 8x8 | Olasılıksal ajan (CSP + hücre olasılığı) | 3000 | 29.24 ± 0.21 | 5.91 | 29 | 14 | 22 | 38 | 49 | 58.9754 |
| 8x8 | DataGenetics olasılık yoğunluğu (gemiler ayrı sayılır) | 3000 | 29.55 ± 0.22 | 6.01 | 29 | 14 | 22 | 38 | 48 | 0.6646 |
| 10x10 | Olasılıksal ajan (CSP + hücre olasılığı) | 3000 | 44.92 ± 0.32 | 9.05 | 44 | 19 | 33 | 58 | 71 | 41.4695 |
| 10x10 | DataGenetics olasılık yoğunluğu (gemiler ayrı sayılır) | 3000 | 44.87 ± 0.33 | 9.21 | 44 | 22 | 33 | 58 | 70 | 1.2297 |
| 10x10_sequential | Olasılıksal ajan (CSP + hücre olasılığı) | 3000 | 44.45 ± 0.33 | 9.12 | 44 | 19 | 33 | 58 | 73 | 38.9769 |
| 10x10_sequential | DataGenetics olasılık yoğunluğu (gemiler ayrı sayılır) | 3000 | 44.81 ± 0.34 | 9.47 | 44 | 21 | 33 | 59 | 72 | 1.1857 |

*ms/atış, oyunlar paralel işçilerle oynatılırken ölçüldü; işlemci paylaşımı yüzünden tek süreç ölçümünden yüksektir (`results/decision_time.md`).*
