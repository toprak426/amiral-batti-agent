# Ana deney sonuçları (9.–11. hafta)

> Sorumlular: **Recep Eray Genç** — 10. hafta: ikili karşılaştırma (maç) modu · 11. hafta: bütün ajanlarla
> 1.000'er oyunluk ana deney (§1–3) · **Bertuğ Has** — 9. hafta: oracle ajanı · 10. hafta: ara sonuçlar ve
> en çok zorlanılan tahtalar (§5) · 11. hafta: ana deney tabloları ve grafikleri (§2–4)
>
> Betikler: `experiments/run_main_experiment.py`, `experiments/decision_time.py`,
> `experiments/plot_main_results.py`, `experiments/analyze_hard_boards.py` ·
> Sonuç dosyaları: `results/main_summary.md`, `results/main_games.csv`, `results/main_win_rates.csv`,
> `results/main_method_usage.md`, `results/decision_time.md`, `results/hard_boards.md`

> **Güncelleme (12. hafta öncesi):** Monte Carlo örnekleyicisi yenilendi (`docs/03` §6) ve bu belgedeki
> bütün deneyler yeniden çalıştırıldı. 6×6 sonuçları değişmedi (orada her tur tam sayım), oracle'ınki de
> değişmedi (oracle aktif isabetle hiç örneklemez). 8×8 ve 10×10'da olasılıksal ajanın sonuçları
> rastlantı sınırları içinde değişti (29,36 → 29,06 ve 45,38 → 45,01 atış). İki örnekleyici de tam
> düzgün olduğundan bu değişiklik yöntemin bir iyileşmesi değil, farklı rastgele sayıların sonucudur.

## 1. Deney düzeni

| | |
|---|---|
| Ajanlar | Rastgele · Hunt-target (klasik) · + dama deseni · + dama + batan gemi bilgisi (en güçlü baseline) · **Olasılıksal ajan** (tam sayım + Monte Carlo, N = 1.000) · **Oracle** (üst sınır) |
| Tahtalar | 6×6 (3, 2, 2) · 8×8 (4, 3, 3, 2) · 10×10 (5, 4, 3, 3, 2) |
| Oyun | Her tahtada 1.000; **bütün ajanlar aynı tahtalarda** (taban tohum 2026, baseline deneyiyle aynı tahtalar) |
| Kaydedilen | Her oyunun atış sayısı ve atış başına karar süresi; maç kazanma oranları; olasılıksal ajanın her turda kullandığı yöntem |
| Çalıştırma | 15 paralel işçi, toplam ~10 dakika. Sonuçlar sıralı çalıştırmayla birebir aynıdır (test edildi) |

**Oracle (Bertuğ, 9. hafta).** Olasılıksal ajanla aynı yöntemle arar; bir gemiye ilk isabette oyun döngüsü
geminin yerini ona açıklar ve ajan kalan hücrelere doğrudan ateş eder (`amiral_batti/agents/oracle.py`).
Yani oracle'ın atışı = arama sırasındaki ıskalamalar + gemi hücreleri. Ana yöntemin ulaşabileceği en iyi
değere yakın bir üst sınırdır.

## 2. Atış sayısı (ana ölçüt)

Ortalama ± %95 güven aralığı (medyan). Düşük daha iyi.

| Ajan | 6×6 | 8×8 | 10×10 |
|---|---:|---:|---:|
| Rastgele | 32,26 ± 0,23 (33) | 59,98 ± 0,26 (61) | 95,27 ± 0,30 (97) |
| Hunt-target (klasik) | 23,96 ± 0,33 (24) | 42,23 ± 0,53 (42) | 66,17 ± 0,79 (66) |
| + dama deseni | 22,21 ± 0,25 (23) | 39,73 ± 0,39 (41) | 60,53 ± 0,54 (62) |
| + dama + batan gemi (en güçlü baseline) | 20,22 ± 0,24 (21) | 35,48 ± 0,36 (36) | 53,73 ± 0,53 (55) |
| **Olasılıksal ajan** | **18,03 ± 0,23 (18)** | **29,06 ± 0,37 (29)** | **45,01 ± 0,57 (44)** |
| Oracle (üst sınır) | 16,54 ± 0,25 (16) | 27,36 ± 0,41 (27) | 42,48 ± 0,60 (42) |

![Ortalama atış](../results/figures/ana_ortalama_atis.png)

| Ölçüt | 6×6 | 8×8 | 10×10 |
|---|---:|---:|---:|
| En güçlü baseline'a göre tasarruf | 2,19 atış (%10,8) | 6,42 atış (%18,1) | 8,73 atış (%16,2) |
| Rastgele ajana göre tasarruf | %44,1 | %51,5 | %52,8 |
| Aynı tahtada en güçlü baseline'dan daha iyi / eşit / kötü | %63,6 / %6,6 / %29,8 | %76,2 / %3,9 / %19,9 | %74,3 / %2,3 / %23,4 |
| **Oracle'a uzaklık:** kapatılan fark (en güçlü baseline → oracle) | **%60** | **%79** | **%78** |
| Kapatılan fark (rastgele → oracle) | %91 | %95 | %95 |

**Bulgular.**

1. **Araştırma sorusunun cevabı:** gözlemlerle tutarlı yerleşimlerden olasılık çıkaran ajan, üç tahtanın
   hepsinde bütün baseline'lardan anlamlı biçimde daha az atış yapıyor (güven aralıkları örtüşmüyor).
   Fark tahta büyüdükçe artıyor: en güçlü baseline'a göre 6×6'da 2,2, 8×8'de 6,4, 10×10'da 8,7 atış.
2. Olasılıksal ajan, en güçlü baseline ile oracle arasındaki farkın 8×8 ve 10×10'da **yaklaşık %80'ini**
   kapatıyor. Oracle aynı yöntemle aradığı için aradaki fark (10×10'da 2,5 atış, gemi başına ~0,5)
   yaklaşık olarak ajanın bir gemiyi bulduktan sonra batırırken yaptığı fazladan atışlardır; yani ana
   yöntem gemiyi bitirmede de en iyiye yakın.
3. Dağılımın tamamı iyileşiyor (tamamlanma eğrisi bütün aralıkta baseline'ların solunda); ama **en kötü
   oyun** iyileşmiyor: 10×10'da olasılıksal ajanın en kötü oyunu 70 atış, en güçlü baseline'ınki 71.
   %90'lık dilimde ise 58'e karşı 64. En kötü oyunların nedeni §5'te.
4. **DataGenetics ile karşılaştırma:** makalede olasılık yoğunluğu yöntemi medyan 42 atış; bizim
   olasılıksal ajanımızda medyan 44, oracle'da 42. Makalenin yöntemi ajan olarak eklenip aynı
   tahtalarda oynatıldığında **bizim ortamımızda o da medyan 44** veriyor; iki yöntemin ortalamaları
   arasındaki fark 6×6 ve 10×10'da anlamlı değil, 8×8'de ajanımız 0,3 atış iyi (3.000'er tahta;
   `docs/04` §7, `results/datagenetics_comparison.md`). Yani makaleyle aradaki fark ajanımızın
   yönteminden değil, ortamın ayrıntılarından (tahta üretimi, kurallar, ölçüm) geliyor; gemileri sırayla
   yerleştiren, düzgün olmayan tahta üretimi de farkı açıklamıyor.

![Tamamlanma eğrisi](../results/figures/ana_tamamlanma.png)

## 3. Kazanma oranı (maç modu, Recep 10. hafta)

İki ajan ayrı tahtalarda sırayla oynar, önce bitiren kazanır; her eşleşme rövanşla iki kez (tahtalar ve
başlama sırası değişerek) oynanır, 1.000 maç (`amiral_batti/match.py`). Olasılıksal ajanın kazanma oranı:

| Rakip | 6×6 | 8×8 | 10×10 |
|---|---:|---:|---:|
| Rastgele | 1,00 | 1,00 | 1,00 |
| Hunt-target (klasik) | 0,80 | 0,90 | 0,91 |
| + dama deseni | 0,77 | 0,88 | 0,88 |
| + dama + batan gemi | 0,65 | 0,78 | 0,75 |
| Oracle | 0,41 | 0,41 | 0,43 |

İlk başlayanın avantajı küçük tahtada belirgin, büyük tahtalarda küçük: olasılıksal ajan ile en güçlü
baseline maçlarında ilk başlayan 6×6'da %55,1, 8×8'de %50,7, 10×10'da %52,5 oranında kazanıyor. Nedeni:
eşit atış sayısında ilk başlayan kazanır ve küçük tahtada eşitlik daha sık (aynı tahtada eşit atış:
%6,6 / %3,9 / %2,3). Bütün çiftler için matris: `results/main_win_rates.csv`.

![Kazanma oranı](../results/figures/ana_kazanma_orani.png)

## 4. Karar süresi ve yöntem kullanımı

Baseline'lar atış başına ~0,0005 ms'de karar verir. Olasılıksal ajan ve oracle olasılık haritası
hesapladığı için binlerce kat yavaştır ama yine de bir atış saniyenin çok altındadır.

Tek süreçte, makine boşken, ilk 100 tahtada ölçüldü (`results/decision_time.md`):

| Tahta | En güçlü baseline | **Olasılıksal ajan** | Oracle |
|---|---:|---:|---:|
| 6×6 | 0,0003 ms/atış | **13,4 ms/atış** (oyun başına 0,24 sn) | 9,5 ms/atış |
| 8×8 | 0,0003 ms/atış | **26,3 ms/atış** (oyun başına 0,71 sn) | 23,2 ms/atış |
| 10×10 | 0,0003 ms/atış | **17,1 ms/atış** (oyun başına 0,49 sn) | 14,2 ms/atış |

En uzun tek karar 0,1–0,5 sn'dir (boş tahta haritasının bir kez hesaplandığı ilk atış ya da büyük bir
tam sayım). 8×8'in 10×10'dan yavaş olmasının nedeni, 8×8'de kararların daha büyük kısmının tam sayımla
verilmesidir (aşağıdaki tablo); tam sayım kesin ama Monte Carlo'dan pahalıdır.

![Karar süresi](../results/figures/ana_karar_suresi.png)

*Grafikteki süreler ana deneyde 15 paralel işçiyle ölçüldü ve işlemci paylaşımı yüzünden yukarıdaki tek
süreç ölçümünden yüksektir.*

**Hangi yöntem ne kadar kullanılıyor?** (olasılıksal ajan, ilk 200 oyun; `results/main_method_usage.md`)

| Tahta | Tam sayım | Monte Carlo | Yaklaşık (son çare) |
|---|---:|---:|---:|
| 6×6 | %100 | %0 | %0 |
| 8×8 | %71,7 | %28,3 | %0 |
| 10×10 | %55,3 | %44,7 | %0 |

Büyük tahtalarda oyunun başı (yerleşim sayısı milyonlar–milyarlar) Monte Carlo ile, devamı yerleşim
sayısı azalınca tam sayımla oynanıyor. Son çare yöntemine hiç düşülmedi (10×10'da 8.915 karar).
Örnekleyici yenilenmeden önce 8.892 kararın 3'ünde düşülüyordu (`docs/03` §6).

## 5. Ajanların en çok zorlandığı tahtalar (Bertuğ, 10. hafta)

Olasılıksal ajanın en çok atış yaptığı %5'lik tahtalar (her boyutta 50) incelendi
(`results/hard_boards.md`).

**Zor tahta herkes için zor mu? Hayır.** Olasılıksal ajanın atış sayısının aynı tahtalarda en güçlü
baseline ile korelasyonu ~0 (r = 0,03 / −0,01 / 0,00), rastgele ajanla ~0. Yalnızca aynı arama
yöntemini paylaşan oracle ile zayıf bir ilişki var (r = 0,33 / 0,30 / 0,18). Yani zorluk büyük ölçüde
tahtanın kendisinden değil, **ajanın arama yolundan** geliyor.

**Tahta özellikleri:**

| Özellik (atış ile korelasyon) | 6×6 | 8×8 | 10×10 |
|---|---:|---:|---:|
| Bütünüyle kenardaki gemi sayısı | 0,39 | 0,23 | 0,17 |
| Kenardaki gemi hücresi sayısı | 0,39 | 0,21 | 0,13 |
| Birbirine değen gemi çifti | −0,18 | −0,03 | 0,00 |

![Zor tahtalar](../results/figures/zor_tahtalar.png)

- **Kenara yerleşmiş gemiler ajanı zorluyor:** kenarda gemi olmayan tahtalarda 6×6'da ortalama 15,6
  atış, üç ya da daha fazla kenar gemisinde 20,9; 10×10'da 42,7'ye karşı 48,6. Nedeni: kenar hücreleri
  daha az yerleşimde yer aldığı için olasılık haritasında düşük olasılık alır ve en son aranır.
- **Bitişik gemilerin belirgin bir etkisi yok** (korelasyon ~0). Olası neden: batan gemi bilgisi ve
  isabet kapsama kısıtı (K5) sayesinde ajan birbirine değen gemilerin isabetlerini karıştırmıyor.
- **Zaman en çok son gemiyi ararken kaybediliyor:** en zor oyunların **tamamında** son bulunan gemi
  2'lik gemi (rastgele seçilen 200 tahtada %52–81). Bu gemi 10×10'da ortalama 63. atışta bulunuyor
  (rastgele grupta 43,1), bulunduktan sonra ise ~1 atışta batırılıyor. Küçük gemi az hücre kapladığı
  için son aşamada bütün hücrelerin olasılığı düşük ve birbirine yakın kalıyor; açgözlü "en olası hücre"
  kuralı burada yavaşlıyor.

**Hata analizi için öneriler:** son gemi kaldığında bilgi kazancına dayalı ya da dama desenli bir arama
kuralı denenebilir. Bu yönde iki kural (küçük gemi ağırlıklı arama, iki adım ileri bakış) 12. hafta
öncesi denendi; ikisi de anlamlı bir kazanç sağlamadı (`docs/04` §7). Önerideki ek deney (gemileri
bilerek zor yerlere, kenarlara yerleştiren rakip) 12. haftada yapıldı: §6.

## 6. Ek deney: zor rakip (12. hafta)

> Betik: `experiments/adversarial_experiment.py` · Sonuçlar: `results/adversarial_summary.md`,
> `results/adversarial_games.csv` · Grafik: `results/figures/zor_rakip.png` · Ayrıntılı yorum: final
> raporu (`docs/09_final_rapor.md` §8.4)

Zor rakip (`amiral_batti/generator.py`, `adversarial_placements`) her tahta için 100 düzgün aday
yerleşim çeker ve gemi hücrelerinin olasılıksal ajanın **boş tahta haritasındaki** olasılıkları toplamı
en düşük olanı seçer: gemileri ajanın en son bakacağı kenar ve köşe hücrelerine kaydırır. Tahtalar
kurallara uygundur ama düzgün dağılımlı değildir. Ajanlar aynı 1.000 zor tahtada oynadı (tohumlar ana
deneyle aynı).

| Ajan (ortalama atış) | 6×6: düzgün → zor | 8×8: düzgün → zor | 10×10: düzgün → zor |
|---|---:|---:|---:|
| Rastgele | 32,26 → 32,50 | 59,98 → 59,94 | 95,27 → 95,60 |
| En güçlü baseline | 20,22 → 19,66 | 35,48 → 34,42 | 53,73 → 53,29 |
| **Olasılıksal ajan** | 18,03 → **22,11** | 29,06 → **33,48** | 45,01 → **49,50** |
| DataGenetics yoğunluğu | 17,95 → 21,76 | 29,61 → 33,75 | 44,82 → 49,60 |
| Olasılıksal ajanın en güçlü baseline'a göre tasarrufu | +2,19 → **−2,44** | +6,42 → +0,95 | +8,73 → +3,79 |

![Zor rakip](../results/figures/zor_rakip.png)

- Zor rakip tahtalarında kenardaki gemi hücresi sayısı iki katından fazla (10×10'da 5,0 → 11,1).
- Olasılıksal ajan (ve aynı önseli kullanan DataGenetics yöntemi) her tahtada ~4,5 atış kötüleşir;
  rastgele ajan etkilenmez, en güçlü baseline biraz iyileşir (birbirine değen gemi azalır).
- Olasılıksal ajan en güçlü baseline'ı 8×8 ve 10×10'da hâlâ geçer, 6×6'da gerisine düşer. Kazancın
  arama kısmı önseli bilmekten gelir; önseli bilen bir rakip bu kısmı tersine çevirir. Hedefleme
  üstünlüğü (kısıtların birlikte kullanılması) büyük tahtada korunur.
