# Ana deney sonuçları (9.–11. hafta)

> Sorumlular: **Recep Eray Genç** — 10. hafta: ikili karşılaştırma (maç) modu · 11. hafta: bütün ajanlarla
> 1.000'er oyunluk ana deney (§1–3) · **Bertuğ Has** — 9. hafta: oracle ajanı · 10. hafta: ara sonuçlar ve
> en çok zorlanılan tahtalar (§5) · 11. hafta: ana deney tabloları ve grafikleri (§2–4)
>
> Betikler: `experiments/run_main_experiment.py`, `experiments/decision_time.py`,
> `experiments/plot_main_results.py`, `experiments/analyze_hard_boards.py` ·
> Sonuç dosyaları: `results/main_summary.md`, `results/main_games.csv`, `results/main_win_rates.csv`,
> `results/main_method_usage.md`, `results/decision_time.md`, `results/hard_boards.md`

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
| **Olasılıksal ajan** | **18,03 ± 0,23 (18)** | **29,36 ± 0,37 (29)** | **45,38 ± 0,58 (45)** |
| Oracle (üst sınır) | 16,54 ± 0,25 (16) | 27,36 ± 0,41 (27) | 42,48 ± 0,60 (42) |

![Ortalama atış](../results/figures/ana_ortalama_atis.png)

| Ölçüt | 6×6 | 8×8 | 10×10 |
|---|---:|---:|---:|
| En güçlü baseline'a göre tasarruf | 2,19 atış (%10,8) | 6,12 atış (%17,3) | 8,35 atış (%15,5) |
| Rastgele ajana göre tasarruf | %44,1 | %51,1 | %52,4 |
| Aynı tahtada en güçlü baseline'dan daha iyi / eşit / kötü | %63,6 / %6,6 / %29,8 | %74,2 / %4,1 / %21,7 | %73,2 / %2,7 / %24,1 |
| **Oracle'a uzaklık:** kapatılan fark (en güçlü baseline → oracle) | **%60** | **%75** | **%74** |
| Kapatılan fark (rastgele → oracle) | %91 | %94 | %95 |

**Bulgular.**

1. **Araştırma sorusunun cevabı:** gözlemlerle tutarlı yerleşimlerden olasılık çıkaran ajan, üç tahtanın
   hepsinde bütün baseline'lardan anlamlı biçimde daha az atış yapıyor (güven aralıkları örtüşmüyor).
   Fark tahta büyüdükçe artıyor: en güçlü baseline'a göre 6×6'da 2,2, 8×8'de 6,1, 10×10'da 8,4 atış.
2. Olasılıksal ajan, en güçlü baseline ile oracle arasındaki farkın 8×8 ve 10×10'da **dörtte üçünü**
   kapatıyor. Oracle aynı yöntemle aradığı için aradaki fark (10×10'da 2,9 atış, gemi başına ~0,6)
   yaklaşık olarak ajanın bir gemiyi bulduktan sonra batırırken yaptığı fazladan atışlardır; yani ana
   yöntem gemiyi bitirmede de en iyiye yakın.
3. Dağılımın tamamı iyileşiyor (tamamlanma eğrisi bütün aralıkta baseline'ların solunda); ama **en kötü
   oyun** iyileşmiyor: 10×10'da olasılıksal ajanın en kötü oyunu 72 atış, en güçlü baseline'ınki 71.
   %90'lık dilimde ise 59'a karşı 64. En kötü oyunların nedeni §5'te.
4. **DataGenetics ile karşılaştırma:** makalede olasılık yoğunluğu yöntemi medyan 42 atış; bizim
   olasılıksal ajanımızda medyan 45, oracle'da 42. Rastgele ve hunt-target ajanlarımız makaleyle aynı
   sonucu verdiği hâlde ana yöntemimiz makalenin bildirdiğinden 3 atış geride. Olası nedenler (henüz
   doğrulanmadı): makalenin tahta üretimi ve eşitlik bozma ayrıntıları, isabet ağırlıklandırması. Bu
   fark 12. hafta hata analizinde incelenecek.

![Tamamlanma eğrisi](../results/figures/ana_tamamlanma.png)

## 3. Kazanma oranı (maç modu, Recep 10. hafta)

İki ajan ayrı tahtalarda sırayla oynar, önce bitiren kazanır; her eşleşme rövanşla iki kez (tahtalar ve
başlama sırası değişerek) oynanır, 1.000 maç (`amiral_batti/match.py`). Olasılıksal ajanın kazanma oranı:

| Rakip | 6×6 | 8×8 | 10×10 |
|---|---:|---:|---:|
| Rastgele | 1,00 | 1,00 | 1,00 |
| Hunt-target (klasik) | 0,80 | 0,88 | 0,91 |
| + dama deseni | 0,77 | 0,88 | 0,89 |
| + dama + batan gemi | 0,65 | 0,77 | 0,74 |
| Oracle | 0,41 | 0,39 | 0,42 |

İlk başlayanın avantajı tahta büyüdükçe azalıyor: olasılıksal ajan ile en güçlü baseline maçlarında ilk
başlayan 6×6'da %55,1, 8×8'de %52,4, 10×10'da %50,2 oranında kazanıyor. Nedeni: eşit atış sayısında ilk
başlayan kazanır ve küçük tahtada eşitlik daha sık (aynı tahtada eşit atış: %6,6 / %4,1 / %2,7). Bütün çiftler için matris: `results/main_win_rates.csv`.

![Kazanma oranı](../results/figures/ana_kazanma_orani.png)

## 4. Karar süresi ve yöntem kullanımı

Baseline'lar atış başına ~0,0005 ms'de karar verir. Olasılıksal ajan ve oracle olasılık haritası
hesapladığı için binlerce kat yavaştır ama yine de bir atış saniyenin çok altındadır.

Tek süreçte, makine boşken, ilk 100 tahtada ölçüldü (`results/decision_time.md`):

| Tahta | En güçlü baseline | **Olasılıksal ajan** | Oracle |
|---|---:|---:|---:|
| 6×6 | 0,0003 ms/atış | **13,6 ms/atış** (oyun başına 0,24 sn) | 9,7 ms/atış |
| 8×8 | 0,0003 ms/atış | **27,0 ms/atış** (oyun başına 0,66 sn) | 23,4 ms/atış |
| 10×10 | 0,0003 ms/atış | **20,3 ms/atış** (oyun başına 0,65 sn) | 14,5 ms/atış |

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
| 8×8 | %71,8 | %28,2 | %0 |
| 10×10 | %55,5 | %44,4 | %0,03 |

Büyük tahtalarda oyunun başı (yerleşim sayısı milyonlar–milyarlar) Monte Carlo ile, devamı yerleşim
sayısı azalınca tam sayımla oynanıyor. Son çare yöntemine 10×10'daki 8.892 kararın yalnızca 3'ünde düşüldü.

## 5. Ajanların en çok zorlandığı tahtalar (Bertuğ, 10. hafta)

Olasılıksal ajanın en çok atış yaptığı %5'lik tahtalar (her boyutta 50) incelendi
(`results/hard_boards.md`).

**Zor tahta herkes için zor mu? Hayır.** Olasılıksal ajanın atış sayısının aynı tahtalarda en güçlü
baseline ile korelasyonu ~0 (r = 0,03 / 0,01 / −0,02), rastgele ajanla ~0. Yalnızca aynı arama
yöntemini paylaşan oracle ile zayıf bir ilişki var (r = 0,33 / 0,22 / 0,15). Yani zorluk büyük ölçüde
tahtanın kendisinden değil, **ajanın arama yolundan** geliyor.

**Tahta özellikleri:**

| Özellik (atış ile korelasyon) | 6×6 | 8×8 | 10×10 |
|---|---:|---:|---:|
| Bütünüyle kenardaki gemi sayısı | 0,39 | 0,23 | 0,18 |
| Kenardaki gemi hücresi sayısı | 0,39 | 0,19 | 0,15 |
| Birbirine değen gemi çifti | −0,18 | −0,01 | 0,00 |

![Zor tahtalar](../results/figures/zor_tahtalar.png)

- **Kenara yerleşmiş gemiler ajanı zorluyor:** kenarda gemi olmayan tahtalarda 6×6'da ortalama 15,6
  atış, üç ya da daha fazla kenar gemisinde 20,9; 10×10'da 43,1'e karşı 50,3. Nedeni: kenar hücreleri
  daha az yerleşimde yer aldığı için olasılık haritasında düşük olasılık alır ve en son aranır.
- **Bitişik gemilerin belirgin bir etkisi yok** (korelasyon ~0). Olası neden: batan gemi bilgisi ve
  isabet kapsama kısıtı (K5) sayesinde ajan birbirine değen gemilerin isabetlerini karıştırmıyor.
- **Zaman en çok son gemiyi ararken kaybediliyor:** en zor oyunların **tamamında** son bulunan gemi
  2'lik gemi (rastgele seçilen 200 tahtada %50–81). Bu gemi 10×10'da ortalama 64. atışta bulunuyor
  (rastgele grupta 43,5), bulunduktan sonra ise ~1 atışta batırılıyor. Küçük gemi az hücre kapladığı
  için son aşamada bütün hücrelerin olasılığı düşük ve birbirine yakın kalıyor; açgözlü "en olası hücre"
  kuralı burada yavaşlıyor.

**Hata analizi için öneriler (12. hafta):** son gemi kaldığında bilgi kazancına dayalı ya da dama desenli
bir arama kuralı denenebilir; önerideki ek deney (gemileri bilerek zor yerlere, örneğin kenarlara
yerleştiren rakip) bu bulgularla doğrudan test edilebilir.
