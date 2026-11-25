# Amiral Battı: Olasılıksal Gemi Bulma Ajanı — Rapor Taslağı

*Yapay Zekâ dersi · Grup 2 · Emir Mutlu, Toprak Gürsoy, Furkan Aydın, Recep Eray Genç, Bertuğ Has*

> Sorumlu: **Bertuğ Has** (3. hafta: problem tanımı ve ilgili çalışmalar bölümleri, baseline grafikleri).
> Bu taslak final raporun ilk bölümleridir; yöntem ve sonuç bölümleri sonraki haftalarda eklenecektir.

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

## 4. Varsayımlar ve sınırlılıklar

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
