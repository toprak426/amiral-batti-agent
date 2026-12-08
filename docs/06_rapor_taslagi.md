# Amiral Battı: Olasılıksal Gemi Bulma Ajanı — Rapor Taslağı

*Yapay Zekâ dersi · Grup 2 · Emir Mutlu, Toprak Gürsoy, Furkan Aydın, Recep Eray Genç, Bertuğ Has*

> **Final sürümü: [`docs/09_final_rapor.md`](09_final_rapor.md)** (PDF: `Amiral_Batti_Ajani_Final_Rapor.pdf`).
> Bu dosya 9. hafta taslağı olarak geçmiş için tutulmaktadır.
>
> Sorumlu: **Bertuğ Has** (8. hafta: problem tanımı ve ilgili çalışmalar bölümleri, baseline grafikleri).
> Bu taslak final raporun ilk bölümleridir. Olasılıksal ajanın yöntemi ve 6×6 sonuçları §4'tedir.
> Monte Carlo, oracle ve üç tahtadaki 1.000'er oyunluk ana deney: `docs/08_ana_deney_sonuclari.md`.
> Yöntem, deney sonuçları, hata analizi ve etik bölümleri 12. haftada bu taslağa eklenecektir.

---

## 1. Giriş ve problem tanımı

Amiral Battı oyununda rakip gemilerinin yerleri bilinmez. Oyuncu her turda bir hücreye ateş eder
ve yalnızca **ıskalama**, **isabet** ya da **battı** bilgisini alır. Amaç bütün gemileri mümkün
olan **en az atışla** bulmaktır. Problem, kısmen gözlemlenebilir bir ortamda **belirsizlik altında
ardışık karar verme ve çıkarım** problemidir. Aynı yapı, kayıp bir gemi ya da uçağın sınırlı
sayıda aramayla bulunmaya çalışıldığı arama problemlerine benzer.

**Girdi:** tahtanın o anki durumu — atış yapılan hücreler ve sonuçları, batan gemilerin konumları
ve henüz batmamış gemilerin uzunlukları.
**Çıktı:** bir sonraki atışın yapılacağı hücre (ör. `E4`).
**Amaç fonksiyonu:** oyunu bitirmek için gereken atış sayısının beklenen değerini en küçüklemek.

**Örnek.** D4 isabet; solundaki C4 ve üstündeki D3 ıskalama. Gözlemlerle tutarlı bütün
yerleşimler sayıldığında D4'teki gemi yalnızca sağa (E4) ya da aşağı (D5) uzanabilir; 6×6 tahtada
(gemiler 3-2-2) iki hücrenin olasılığı da 1226/2133 ≈ 0,575'tir. F4 de ıskalama ise
`P(D5) ≈ 0,70 > P(E4) ≈ 0,45` olur ve ajan D5'e ateş eder.

**Araştırma sorusu.** Geçmiş isabet ve ıskalamalardan bütün kısıtlara uyan gemi yerleşimlerini
çıkaran olasılıksal bir ajan, rastgele ve hunt-target ajanlarına göre gemileri ne kadar daha az
atışla bulur? Bu fark tahta büyüdükçe (6×6 → 8×8 → 10×10) nasıl değişir?

**Ortam (PEAS).** Performans: atış sayısı (ikincil: karar süresi, kazanma oranı, oracle'a uzaklık).
Ortam: gizli `n×n` tahta ve filo. Eyleyici: bir hücreye ateş. Algılayıcı: ıskalama / isabet / battı
(+ batan geminin hücreleri). Ortam **kısmen gözlemlenebilir, deterministik, ardışık, statik, ayrık
ve tek ajanlıdır** (gerekçeler: `02_peas_ve_ortam.md`).

**Yaklaşım.** Projede makine öğrenmesi yoktur; ajan kararını **arama, kısıt tatmini ve olasılıksal
çıkarımla** verir. Gemi yerleşimleri bir CSP olarak modellenir (değişken: batmamış her gemi; alan:
gemi konumları; kısıtlar: sığma, çakışmama, ıskalama, batık gemi, isabet kapsama, batmamışlık).
Bir hücrenin olasılığı, onu kaplayan tutarlı yerleşim sayısının toplam tutarlı yerleşim sayısına
oranıdır. 6×6'da bütün yerleşimler tam sayılır; 10×10'da yerleşim sayısı ~15 milyara çıktığından
Monte Carlo örnekleme kullanılır.

## 2. İlgili çalışmalar

**Stanford CS221 Go projesi (Benjamin ve Jevning, 2013).** Rastgele, minimax (alfa-beta),
sezgisel minimax, Monte Carlo ve Monte Carlo + UCT ajanlarını Go'da birbirine karşı ve 5×5, 9×9,
19×19 tahtalarda karşılaştırır. Rastgele ajan baseline'dır; UCT en güçlü ajandır (rastgeleye karşı
%98 galibiyet) ama 19×19'da hamle başına 30 sn yetmez, 10 dk gerekir ve bir oyun 14 saati aşar.
Düz minimax dallanma faktörü yüzünden yalnızca ≤5×5'te çalışır. Projemiz bu deney düzenini
(baseline, aynı oyunda karşılaştırma, tahta boyutuyla ölçeklenme, hız–kalite ödünleşimi) alır.

**Stanford CS221 Trip Planner projesi (2013).** Gezi planlamayı faktör grafı / CSP olarak modeller:
her etkinlik bir değişken, alanı *(önceki etkinlik × zaman aralığı)*; tekli (tercih), ikili (sıra ve
yol süresi) ve n-li (öğün başına tek restoran) kısıtlar. Geri izlemeli arama + MRV + yay
tutarlılığıyla çözülür; açgözlü baseline'ın 6 etkinliğine karşı 7 etkinlik planlar. Zaman birimi
küçüldükçe alanların patlaması ve önerilen çözümün örnekleme (Gibbs) olması, bizim 10×10'da tam
sayımdan Monte Carlo'ya geçişimizle aynı gerekçedir.

**DataGenetics Amiral Battı analizi (Berry, 2011).** 10×10 tahtada (5-4-3-3-2) stratejileri
simülasyonla karşılaştırır: rastgele atış medyan 97, dama desenli hunt-target medyan 64, olasılık
yoğunluğu yöntemi medyan 42 atış (en kötü 73). Olasılık yoğunluğu kalan her gemiyi **ayrı ayrı**
sayıp toplar ve isabetleri sezgisel ağırlıkla işler. Bizim ajanımız bütün gemileri ve kısıtları
**birlikte** çözerek düzgün önsel altında kesin sonsal olasılığı hesaplar; bunun atış sayısına
etkisi ölçülecektir.

**Ders kitabı (Russell ve Norvig, AIMA 4. baskı).** PEAS ve ortam özellikleri (Bölüm 2),
kısmi gözlemde inanç durumu (Bölüm 4.4), CSP ve geri izlemeli arama (Bölüm 6), olasılıksal çıkarım
ve Monte Carlo (Bölüm 12–13).

## 3. Ön sonuçlar: baseline ajanlar

Dört baseline, her tahta boyutunda **aynı 1.000 tahtada** çalıştırıldı (taban tohum 2026):

| Ajan | Açıklama |
|---|---|
| Rastgele | Ateş edilmemiş hücrelerden düzgün rastgele |
| Hunt-target (klasik) | DataGenetics: isabete kadar rastgele, sonra komşuları yığından dene |
| Hunt-target + dama | Hunt modunda yalnızca (satır+sütun) çift hücreler |
| Hunt-target + dama + batan gemi | Ek olarak batan gemi bilgisini kullanır (en güçlü baseline) |

**Ortalama / medyan atış sayısı** (tam tablo, güven aralıkları ve yüzdelikler: `results/baseline_summary.md`):

| Tahta | Rastgele | Hunt-target (klasik) | + dama | + dama + batan gemi |
|---|---:|---:|---:|---:|
| 6×6 (36 hücre) | 32,3 / 33 | 24,0 / 24 | 22,2 / 23 | **20,2 / 21** |
| 8×8 (64 hücre) | 60,0 / 61 | 42,2 / 42 | 39,7 / 41 | **35,5 / 36** |
| 10×10 (100 hücre) | 95,3 / 97 | 66,2 / 66 | 60,5 / 62 | **53,7 / 55** |

![Ortalama atış sayısı](../results/figures/baseline_ortalama_atis.png)

![Tamamlanma eğrisi](../results/figures/baseline_tamamlanma_egrisi.png)

**Gözlemler.**

1. **Literatürle uyum.** 10×10'da rastgele ajanın medyanı 97, dama desenli klasik hunt-target'ın
   medyanı 62'dir; DataGenetics'te bu değerler 97 ve 64'tür. Ortamımız ve baseline'larımız
   literatürle tutarlıdır.
2. **Rastgele ajan neredeyse bütün tahtayı tarar:** 10×10'da 100 hücrenin ortalama 95'ine ateş
   eder; oyunların %16,4'ü ancak 100. atışta biter ve %98,8'i 78 atıştan uzun sürer
   (DataGenetics: %17 ve %99).
3. **Hedefleme (target modu) en büyük kazancı verir:** klasik hunt-target rastgeleye göre atış
   sayısını 6×6'da %26, 10×10'da %31 azaltır. En güçlü baseline bu kazancı %37 (6×6) ve %44 (10×10)
   seviyesine çıkarır. Kazanç tahta büyüdükçe artar.
4. **Dama deseni ve batan gemi bilgisi bilgiyi daha iyi kullanır:** 10×10'da her biri ~6 atış
   kazandırır; dağılım da daralır (std 12,7 → 8,6), yani en kötü oyunlar belirgin biçimde iyileşir.
5. **İkili karşılaştırma:** 10×10'da en güçlü baseline rastgele ajana karşı oyunların tamamını,
   klasik hunt-target'a karşı ~%78'ini kazanır (`results/baseline_summary.md`).
6. Baseline'ların karar süresi atış başına ~0,0004 ms'dir; olasılıksal ajanın ek hesap maliyeti
   bu değerle karşılaştırılacaktır.

**CSP'nin ilk çıktısı.** 6×6 boş tahtada gözlemlerle tutarlı **56.824**, 8×8'de **19.999.324**
yerleşim tam olarak sayıldı; 10×10 için Monte Carlo tahmini **≈ 15 milyar**dır
(`results/layout_counts.md`). Aşağıdaki şekil, geri izlemeli CSP çözücü ve olasılık fonksiyonunun
öneri örneği için ürettiği olasılık haritalarıdır:

![Olasılık haritaları](../results/figures/olasilik_haritalari_6x6.png)

## 4. Yöntem: olasılıksal ajan (9. hafta)

Ajan her turda gözlemi (ıskalamalar, isabetler, batan gemiler) bir CSP'ye çevirir. Geri izlemeli
çözücüyle gözlemlerle tutarlı **bütün** filo yerleşimlerini bulur. Her hücre için

```
P(h) = (h'yi kaplayan tutarlı yerleşim sayısı) / (tutarlı yerleşim sayısı)
```

olasılığını hesaplar ve ateş edilmemiş hücreler arasında P'si en yüksek olana ateş eder. Her geçerli
yerleşim önsel olarak eşit olası kabul edildiğinden (tahta üretimi de düzgündür) bu değer, gözlemler
verildiğinde hücrede gemi olmasının **kesin sonsal olasılığıdır**. Bu açgözlü (greedy) karar
kuralı tek adımda isabet olasılığını en büyüklemektir. Hunt ve target modları ayrıca yazılmamıştır:
ikisi de aynı haritadan kendiliğinden çıkar. Ayrıntılar: `docs/04_olasilik_yontemi.md` §5,
kod: `amiral_batti/agents/probabilistic.py`.

DataGenetics'in olasılık yoğunluğu yönteminden farkı şudur: o yöntem gemileri **ayrı ayrı** sayar
ve isabetleri sezgisel ağırlıkla işler. Bizim ajanımız bütün gemileri ve K1–K6 kısıtlarını
**birlikte** çözer. Örneğin iki geminin aynı hücreye düştüğü imkânsız durumları saymaz; bir
isabetin mutlaka bir gemi tarafından kaplanması gerektiğini kesin kısıt olarak kullanır.

**Hesaplama sınırı.** Tam sayım 6×6'da her turda yapılabilir: boş tahtada 56.824 yerleşim vardır ve
bu sonuç önbelleğe alınır. 8×8 ve 10×10'da oyunun başındaki yerleşim sayısı (≈ 20 milyon,
≈ 15 milyar) tam sayım için çok büyüktür. Bu turlarda ajan gözlemlerle tutarlı yerleşimlerden
1.000 **düzgün dağılımlı Monte Carlo örneği** çeker ve olasılığı örneklerdeki orandan tahmin eder;
yerleşim sayısı yeterince azalınca tam sayıma geçer (`docs/03` §6, `docs/04` §5).

### 4.1 Sonuç: 6×6, aynı 1.000 tahta

| Ajan | Ortalama ± %95 GA | Medyan | %90 | Maks | ms/atış |
|---|---:|---:|---:|---:|---:|
| Rastgele | 32,26 ± 0,23 | 33 | 36 | 36 | 0,0002 |
| Hunt-target (klasik) | 23,96 ± 0,33 | 24 | 31 | 36 | 0,0002 |
| Hunt-target + dama | 22,21 ± 0,25 | 23 | 27 | 32 | 0,0002 |
| Hunt-target + dama + batan gemi | 20,22 ± 0,24 | 21 | 25 | 29 | 0,0002 |
| **Olasılıksal ajan (CSP)** | **18,03 ± 0,23** | **18** | **23** | **27** | 8,87 |

![Olasılıksal ajan, 6x6](../results/figures/olasiliksal_6x6.png)

**Gözlemler.**

1. Olasılıksal ajan en güçlü baseline'dan ortalamada **2,19 atış (%10,8)**, rastgele ajandan
   **%44,1** daha az atış yapar. Güven aralıkları örtüşmez.
2. Aynı tahtada oynanan oyunların %63,6'sında en güçlü baseline'dan iyi, %6,6'sında eşit,
   %29,8'inde kötüdür; kazanma oranı 0,658'dir. Klasik hunt-target'a karşı kazanma oranı 0,808'dir.
3. En kötü oyun da iyileşir: en fazla 27 atış (en güçlü baseline 29, rastgele 36). Tamamlanma
   eğrisi bütün aralıkta en soldadır.
4. Bedeli karar süresidir: atış başına ~9 ms, baseline'larda ~0,0002 ms. Süre ilk turlarda en
   yüksektir (boş tahta haritası önbellekten gelir, ikinci atışta hâlâ çok yerleşim vardır) ve oyun ilerledikçe milisaniyelerin altına iner. 6×6'da bir oyun yine
   de saniyenin altında biter.

Tam tablo ve ikili karşılaştırmalar: `results/probabilistic_6x6_summary.md`
(komut: `python experiments/run_probabilistic.py`).

**8×8 ve 10×10.** Önceki 100 oyunluk ön sonuçların (`results/probabilistic_8x8_summary.md`,
`results/probabilistic_10x10_summary.md`; oyunun başında geçici yaklaşık yöntemle) yerini, Monte
Carlo ve oracle eklendikten sonra yapılan 1.000'er oyunluk ana deney aldı:
`docs/08_ana_deney_sonuclari.md`.

## 5. Varsayımlar ve sınırlılıklar

- Gemiler yatay/dikeydir, değebilir, çakışamaz. Gemi battığında ortam batan geminin hücrelerini bildirir.
- Rakip gemilerini düzgün rastgele yerleştirir; ajan da her geçerli yerleşimi eşit olası kabul eder.
  Hasmane yerleştirme ek deneydir.
- Isabet/ıskalama bilgisi kesindir; gerçek arama-kurtarma problemlerine doğrudan genellenemez.
- Karar süreleri tek bir dizüstü bilgisayarda (Python 3.13, Windows) ölçülmüştür.

## Kaynaklar

1. Stanford CS221, *Final Project Guidelines* ve örnek projeler: github.com/stanford-cs221/sample-projects
2. S. Benjamin ve C. Jevning, *Go*, Stanford CS221 final raporu, 2013 (shaun2-cjevning-go.pdf).
3. Stanford CS221, *Trip Planner Final Report*, Aralık 2013 (billyjun-cntwarin-trip.pdf).
4. N. Berry, "Battleship", DataGenetics, 2011. datagenetics.com/blog/december32011
5. S. Russell ve P. Norvig, *Artificial Intelligence: A Modern Approach*, 4. baskı, Pearson, 2020.
