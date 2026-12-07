# Arama kuralı denemeleri: açgözlü kurala iki iyileştirme adayı

Sorumlu: Emir Mutlu. Komut: `python experiments/search_rule_trials.py --games 2000` · Tarih: 2026-12-07 05:36 · Süre: 26.9 dk

10x10, ana deneyden ayrı **2.000 tahta** (tahta 1000–2999, taban tohum 2026); bütün kurallar aynı tahtalarda. **Fark** = kural − açgözlü kural (negatif: daha az atış); %95 güven aralığı eşleştirilmiş farklardan. Iskalamalar: *arama* = aktif isabet yokken, *hedef* = aktif isabet varken. Kuralların tanımı: `experiments/search_rule_trials.py`.

| Kural | Ortalama atış (medyan) | Arama ıskalaması | Hedef ıskalaması | Fark ± %95 GA | Anlamlı mı? | ms/atış |
|---|---:|---:|---:|---:|---|---:|
| Açgözlü (ana yöntem) | 44,88 (44) | 23,00 | 4,87 | – | – | 43,2 |
| Küçük gemi ağırlıklı, α = 0,5 | 44,61 (44) | 22,69 | 4,91 | −0,27 ± 0,48 | hayır | 41,4 |
| Küçük gemi ağırlıklı, α = 1 | 44,45 (44) | 22,51 | 4,94 | −0,43 ± 0,51 | hayır | 40,8 |
| Küçük gemi ağırlıklı, α = 2 | 44,69 (44) | 22,79 | 4,90 | −0,18 ± 0,52 | hayır | 41,0 |
| İki adım ileri bakış (her tur) | 47,98 (47) | 21,65 | 9,32 | +3,10 ± 0,57 | evet | 50,6 |
| İki adım ileri bakış (yalnızca arama) | 44,77 (44) | 22,88 | 4,89 | −0,11 ± 0,50 | hayır | 45,8 |

*ms/atış 15 paralel işçiyle ölçüldü; tek süreç ölçümünden yüksektir.*
