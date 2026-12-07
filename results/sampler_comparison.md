# Monte Carlo örnekleyicisi: eski (çapalı) ve yeni (isabet kapsamalı) öneri

Sorumlu: Emir Mutlu. Komut: `python experiments/compare_samplers.py` · Tarih: 2026-12-07 05:00

Olasılıksal ajanın ana deney tahtalarındaki ilk 100 oyununda Monte Carlo ile karar verilen ve aktif isabet bulunan **bütün turlar**; iki örnekleyici aynı gözlemden 1.000 örnek ister (deneme bütçesi 200.000). İkisi de tam düzgündür; fark kabul oranı, süre ve güvenilirliktedir. *Kapsama sınırı*: kapsama sayısı 20.000'i aştığı için isabetlerin bir kısmının örnekten sonra denetlendiği tur (`amiral_batti/sampling.py`).

## 8x8

| Aktif isabet | Tur | Kabul oranı (eski → yeni) | Süre, ms (eski → yeni) | 1.000 örneğe ulaşılamayan tur (eski → yeni) | Kapsama sınırına ulaşılan tur (yeni) |
|---|---:|---:|---:|---:|---:|
| 1 | 199 | %34.8 → %55.3 | 4.3 → 3.1 | 0 → 0 | 0 |
| 2 | 125 | %20.2 → %60.3 | 8.2 → 2.9 | 0 → 0 | 0 |
| 3 | 58 | %9.7 → %66.4 | 21.3 → 2.9 | 1 → 0 | 0 |
| 4 | 10 | %1.0 → %74.6 | 133.0 → 2.9 | 1 → 0 | 0 |
| 5+ | 4 | %0.4 → %86.3 | 252.0 → 2.2 | 3 → 0 | 0 |

## 10x10

| Aktif isabet | Tur | Kabul oranı (eski → yeni) | Süre, ms (eski → yeni) | 1.000 örneğe ulaşılamayan tur (eski → yeni) | Kapsama sınırına ulaşılan tur (yeni) |
|---|---:|---:|---:|---:|---:|
| 1 | 392 | %35.6 → %57.5 | 4.7 → 3.5 | 0 → 0 | 0 |
| 2 | 267 | %22.0 → %62.3 | 9.1 → 3.3 | 0 → 0 | 0 |
| 3 | 177 | %13.9 → %65.3 | 18.1 → 3.7 | 2 → 0 | 0 |
| 4 | 96 | %11.8 → %65.8 | 28.2 → 5.2 | 2 → 0 | 2 |
| 5+ | 30 | %0.6 → %72.3 | 206.5 → 9.1 | 18 → 0 | 2 |

**Yorum.** Eski öneride kabul oranı her yeni isabetle yaklaşık yarıya iner, çünkü çapa dışındaki isabetlerin rastlantıyla kaplanması gerekir. Yeni öneride isabetler kapsama olarak önceden yerleştirildiği için kabul oranı yalnızca serbest gemilerin çakışma oranına bağlıdır ve isabet sayısıyla düşmez; yalnızca kapsama sınırına ulaşılan nadir turlarda (son sütun) düşer. Ayrıntı: `amiral_batti/sampling.py`, `docs/03_csp_modeli.md` §6.
