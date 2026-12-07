# İlgili çalışmalar

> Sorumlu: **Bertuğ Has** (6. hafta) · DataGenetics bölümü: **Furkan Aydın** ile ortak
> Kaynaklar proje önerisindeki [1]–[5] numaralı kaynaklardır.

Bu belge projenin dayandığı üç çalışmayı özetler ve her birinden neyi aldığımızı açıkça yazar.

---

## 1. Stanford CS221 — Go projesi (S. Benjamin ve C. Jevning, Aralık 2013) [2]

**Problem.** Go oynayan bir bilgisayar oyuncusunu farklı yöntemlerle kurmak ve bu yöntemleri hem
birbirine karşı hem de tahta boyutuna göre (5×5 küçük, 9×9 orta, 19×19 büyük) karşılaştırmak.
Yazarlar Go'nun asıl zorluğunu dallanma faktörü olarak tanımlar: satrançta başlangıçta ~20 hamle
varken Go'da 361 hamle (simetri dikkate alınırsa 50) vardır ve hamlelerin çoğu kurallara uygundur.

**Karşılaştırılan ajanlar.**

| Ajan | Nasıl çalışır | Not |
|---|---|---|
| Rastgele | Kurallara uygun hamleler arasından düzgün dağılımla seçer | **Baseline**; en hızlı ajan, bütün boyutlarda oynar |
| Minimax (alfa-beta) | Derinlik 2–4; değerlendirme: atari'deki taşlar, esir sayısı, taş sayısı, skor | Dallanma yüzünden yalnızca ≤ 5×5'te kullanılabildi |
| Sezgisel minimax | Rakibin yalnızca kendi taşlarına yakın hamlelerini, kendisinin yalnızca mevcut taşlara komşu hamlelerini dener; tehdit altındaki zincirleri tespit eder | 19×19 dahil bütün boyutlarda, hamle başına < 30 sn |
| Monte Carlo | Derinlik-2 arama; değerlendirme oyun sonuna kadar rastgele simülasyonla ("depth charge") | |
| Monte Carlo + UCT | Bellekte arama ağacı, UCB formülüyle çocuk seçimi, hamle başına 30 sn | En güçlü ajan |

**Sonuçlar.** Kazanma oranları (oynanabildikleri boyutların ortalaması): rastgele ajan minimax'a
%82, UCT'ye %98 oranında kaybetti. UCT; rastgeleye %98, minimax'a %83, sezgisel minimax'a %78,
Monte Carlo'ya %81 kazandı. Sezgisel minimax, Monte Carlo'yu %76 (9×9'da %90) yendi.
**Tahta boyutunun etkisi:** 19×19'da UCT 30 sn içinde yeterli simülasyon yapamadı ve çok kötü
oynadı; hamle başına süre 10 dakikaya çıkarılınca iyileşti ama bir oyun 14 saatten uzun sürdü.

**Vardıkları sonuç.** Hızlı ama optimal olmayan sezgisel yaklaşım ile yavaş ama güçlü simülasyon
yaklaşımı arasında bir **hız–doğruluk ödünleşimi** vardır.

**Bizim projeye kattığı:**

- Rastgele ajanı **alt sınır (baseline)** olarak almak ve ajanları **aynı oyunda** karşılaştırmak.
- **Üç tahta boyutunda** (bizde 6×6, 8×8, 10×10) karşılaştırma yaparak yöntemin ölçeklenmesini incelemek.
  Go'da büyük tahtada tam arama nasıl imkânsızlaşıyorsa, bizde de 10×10'da bütün yerleşimleri
  saymak imkânsızlaşır (~15 milyar yerleşim, bkz. `results/layout_counts.md`).
- Karar süresini bir **metrik** olarak ölçmek ve süre–kalite ödünleşimini (bizde Monte Carlo örnek
  sayısı) göstermek.
- Kazanma oranı metriği. Go iki oyunculu bir oyundur; Amiral Battı'da her oyuncu rakibin tahtasını
  ayrı arar. Bu yüzden kazanma oranını "iki ajan ayrı tahtalarda aynı anda oynar, gemileri önce
  bitiren kazanır" diye tanımladık (bkz. `05_degerlendirme_metrikleri.md`).

---

## 2. Stanford CS221 — Trip Planner projesi (Aralık 2013) [3]

**Problem.** Kullanıcının istediği etkinlikleri (anahtar kelime; etkinlik / restoran / otel türü;
1–5 tercih ağırlığı ya da "mutlaka" anlamında 5+; istenen süre; zaman aralığı; isteğe bağlı konum)
alıp Yelp'teki işletmelerden, verilen amaç fonksiyonuna göre en iyi gezi programını üretmek.
Kapsam Toronto ile sınırlandırılmıştır.

**Seyahat süresi tahmini (arama problemi).** Google Distance Matrix API günde 2.500 sorgu ile
sınırlı olduğundan şehir bir ızgara (mesh) olarak modellenmiş, yalnızca 8 komşu arasındaki süreler
sorgulanmış ve uzak noktalar arası süre **tek biçimli maliyet araması (UCS)** ile bulunmuştur.
Hücre içi mesafeler doğrusal regresyonla tahmin edilmiş; tahminler gerçeği ~1,25 kat aşmıştır.

**Baseline.** En erken bitiş zamanı önce (EDF) fikrine dayanan açgözlü (greedy) bir zamanlayıcı.

**Ana yöntem: CSP / faktör grafı.** Her etkinlik isteği bir değişkendir; alanı
*(önceki etkinlik) × (geçerli zaman aralığı)* çiftleridir. Kısıtlar üç türdür:

1. **Tekli** potansiyel: kullanıcının tercihi ile Yelp puanının uyumu (5+ etkinlik seçilmezse 0).
2. **İkili** potansiyel: iki etkinliğin sırası tutarlı mı, aradaki yol ve bekleme süresi.
3. **n-li** potansiyel: her öğün için tek restoran, tek otel.

Çözüm, derste görülen **geri izlemeli arama** ile en büyük ağırlıklı atama olarak bulunur;
en kısıtlı değişken (MRV), en az kısıtlayan değer ve yay tutarlılığı sezgiselleri kullanılmıştır.

**Sonuçlar.** Örnek bir senaryoda açgözlü baseline 6 etkinlik planlayabilirken CSP 7 etkinlik
planlamıştır. Zaman birimi 1 saatten küçük seçildiğinde **alanlar çok büyüyüp arama pratikte
çözülemez hâle gelmiştir**. Gelecek çalışma olarak üstel arama uzayıyla başa çıkmak için
**Gibbs örneklemesi** gibi yaklaşık çıkarım yöntemleri önerilmiştir.

**Bizim projeye kattığı:**

- Gerçek bir problemi **değişken / alan / tekli-ikili-global kısıt** diliyle CSP olarak modellemek
  (bizde: gemiler = değişkenler, konumlar = alanlar, K1–K6 kısıtları; bkz. `03_csp_modeli.md`).
- Geri izlemeli arama + MRV + çıkarım (bizde ileri kontrol) kullanmak.
- **Alan büyüyünce tam aramanın çökmesi ve çözümün örnekleme olması**: Trip Planner'ın gelecek
  çalışma olarak önerdiği yaklaşık çıkarımı biz 10×10 tahtada Monte Carlo örnekleme ile yapacağız.

---

## 3. Nick Berry — DataGenetics Amiral Battı analizi (2011) [4]

**Ortam.** 10×10 tahta, 5 gemi (5, 4, 3, 3, 2; toplam 17 hücre). Gemiler yatay/dikey, birbirine
değebilir ama çakışamaz. Bizim 10×10 ortamımız bununla **aynıdır**.

| Strateji | Nasıl çalışır | Makalede bildirilen sonuç |
|---|---|---|
| Rastgele | Ateş edilmemiş hücrelerden rastgele | 100 milyon simülasyon; oyunların ~%50'si 96 atışta biter; %99'u 78 atıştan fazla sürer; karşılaştırmada **medyan 97** |
| Hunt/target | Hunt: rastgele. Target: isabetin K-G-D-B komşularını yığına (stack) ekle, yığından çek | Yalnızca grafik ve örnek oyun (53 atış); sayı verilmemiş |
| Hunt/target + parity | Hunt modunda yalnızca dama deseninin bir rengine ateş | **medyan 64** |
| Olasılık yoğunluğu | Her turda kalan her gemi için tahtadaki bütün uygun konumları say, konumların kapladığı hücrelere +1 ekle; en yüksek hücreye ateş. Target modunda isabetten geçen konumlara büyük ağırlık ver | **medyan 42**, en kötü oyun **73** atış |

> **Dikkat (sunum/rapor için):** Makale **medyan** değerleri verir (97 / 64 / 42). Proje önerisinde
> yazan "hunt-target 66, dama desenli 65, olasılık yoğunluğu 44" değerleri makale metniyle birebir
> örtüşmemektedir; sunumda makaledeki medyanların kullanılması önerilir. Bizim ölçümümüzde klasik
> hunt-target'ın **ortalaması** 66,2'dir (bkz. `results/baseline_summary.md`).

**Bizim uygulamamızla doğrulama (10×10, 1.000 oyun, aynı tahtalar):**

| Strateji | DataGenetics (medyan) | Bizim ölçüm (medyan) | Bizim ölçüm (ortalama) |
|---|---:|---:|---:|
| Rastgele | 97 | 97 | 95,3 |
| Hunt/target (klasik) | — | 66 | 66,2 |
| Hunt/target + parity (klasik) | 64 | 62 | 60,5 |

Rastgele ajanda dağılımın kuyruğu da örtüşür: oyunların %16,4'ü 100 atışın tamamını gerektirir
(DataGenetics: %17) ve %98,8'i 78 atıştan uzun sürer (DataGenetics: %99).
Rastgele ajan birebir aynı sonucu verir; klasik dama desenli sürüm 2 atış farkla tutarlıdır
(fark, makaledeki komşu sırası gibi ayrıntılardan kaynaklanabilir). Bu, oyun ortamımızın ve
baseline'larımızın literatürle uyumlu olduğunu gösterir.

**DataGenetics'in olasılık yoğunluğu yöntemi ile bizim yöntemimizin farkı:**

1. DataGenetics her gemiyi **ayrı ayrı** sayıp toplar: iki geminin aynı hücreye düştüğü
   (aslında imkânsız) yerleşimler de sayılır. Bizim ajanımız bütün gemileri **birlikte** CSP olarak
   çözer; yalnızca çakışmayan, bütün gözlemlerle tutarlı **tam filo yerleşimlerini** sayar.
2. DataGenetics isabetleri "büyük ağırlık" sezgiseliyle işler. Bizde isabet kapsama (K5) ve
   batmamışlık (K6) **kesin kısıtlardır**; bu, düzgün önsel dağılım altında tam sonsal olasılığı verir.
3. Bu farkın atış sayısına etkisi projenin ölçeceği ana sorulardan biridir. *(Ölçüldü, 12. hafta
   öncesi: iki yöntem aynı tahtalarda neredeyse aynı sayıda atış yapıyor; fark olasılıkların
   doğruluğunda. Ayrıntı: `docs/04` §7, `results/datagenetics_comparison.md`.)*

---

## 4. Ders kitabı [5]

S. Russell ve P. Norvig, *Artificial Intelligence: A Modern Approach*, 4. baskı:

- **Bölüm 2** — Ajanlar, PEAS tanımı ve ortam özellikleri (bkz. `02_peas_ve_ortam.md`).
- **Bölüm 4.4** — Kısmen gözlemlenebilir ortamlarda **inanç durumu** (belief state). Bizim
  "gözlemlerle tutarlı yerleşimler kümesi" tam olarak ajanın inanç durumudur.
- **Bölüm 6** — Kısıt tatmini problemleri: geri izlemeli arama, MRV, ileri kontrol, yay tutarlılığı.
- **Bölüm 12–13** — Olasılık ve Bayes çıkarımı; Monte Carlo ile yaklaşık çıkarım.
