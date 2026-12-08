---
title: "Amiral Battı: Olasılıksal Gemi Bulma Ajanı"
subtitle: "Final raporu · Yapay Zekâ dersi · Grup 2"
author: "Emir Mutlu, Toprak Gürsoy, Furkan Aydın, Recep Eray Genç, Bertuğ Has"
date: "Aralık 2026"
lang: tr
---

## Özet

Amiral Battı'da rakip gemilerini **en az atışla** bulan bir ajan geliştirdik. Ajan her atıştan sonra
ıskalama, isabet ve batan gemi bilgilerini bir **kısıt tatmini problemine (CSP)** çevirir, gözlemlerle
çelişmeyen gemi yerleşimlerinden her hücrenin **gemi içerme olasılığını** hesaplar ve en olası hücreye
ateş eder. Küçük durumda bütün yerleşimler geri izlemeli bir çözücüyle **tam sayılır**; 10×10'da boş
tahtada ≈ 15 milyar yerleşim olduğundan bu durumlarda yerleşimler **düzgün dağılımlı Monte Carlo
örneklemeyle** tahmin edilir. Ajanı rastgele ajan, üç hunt-target sürümü ve bir üst sınır (oracle)
ajanıyla 6×6, 8×8 ve 10×10 tahtalarda **aynı 1.000'er tahtada** karşılaştırdık.

Olasılıksal ajan üç tahtada da bütün baseline'lardan anlamlı biçimde daha az atış yapıyor. 10×10'da
ortalama atış sayısı en güçlü baseline'da 53,7, olasılıksal ajanda **45,0**, oracle'da 42,5'tir. Ajan,
en güçlü baseline ile oracle arasındaki farkın 8×8 ve 10×10'da yaklaşık **%80'ini** kapatıyor ve iki
ajanın yarıştığı maçlarda en güçlü baseline'ı %65–78 oranında yeniyor. Fark tahta büyüdükçe artıyor.
Karar süresi atış başına 13–26 ms'dir. Hata analizinde zorluğun tahtadan çok ajanın arama yolundan
geldiğini, en uzun oyunlarda zamanın son kalan 2'lik gemiyi ararken kaybedildiğini gördük. Ek deneyde
gemileri ajanın en son bakacağı kenar hücrelerine yerleştiren bir **"zor rakip"** kurduk: ajanın "her
yerleşim eşit olası" varsayımı bilerek bozulunca ajan ~4,5 atış kötüleşiyor; en güçlü baseline'a göre
üstünlüğü 10×10'da 8,7'den 3,8 atışa iniyor, 6×6'da tersine dönüyor (§8.4).

---

## 1. Giriş ve problem tanımı

Amiral Battı oyununda rakip gemilerinin yerleri bilinmez. Oyuncu her turda bir hücreye ateş eder ve
yalnızca **ıskalama**, **isabet** ya da **battı** bilgisini alır. Amaç bütün gemileri mümkün olan **en az
atışla** bulmaktır. Problem, kısmen gözlemlenebilir bir ortamda **belirsizlik altında ardışık karar verme
ve çıkarım** problemidir. Aynı yapı, kayıp bir gemi ya da uçağın sınırlı sayıda aramayla bulunmaya
çalışıldığı arama problemlerine benzer.

- **Girdi:** tahtanın o anki durumu: atış yapılan hücreler ve sonuçları, batan gemilerin konumları ve
  henüz batmamış gemilerin uzunlukları.
- **Çıktı:** bir sonraki atışın yapılacağı hücre (ör. `E4`).
- **Amaç:** oyunu bitirmek için gereken atış sayısının beklenen değerini en küçüklemek.

**Örnek.** 6×6 tahtada (gemiler 3, 2, 2) D4 isabet, solundaki C4 ve üstündeki D3 ıskalama olsun.
Gözlemlerle tutarlı bütün yerleşimler sayıldığında D4'teki gemi yalnızca sağa (E4) ya da aşağı (D5)
uzanabilir; iki hücrenin olasılığı da 1226/2133 ≈ 0,575'tir. F4 de ıskalama olursa yatay 3'lük gemi
imkânsızlaşır, `P(D5) ≈ 0,70 > P(E4) ≈ 0,45` olur ve ajan D5'e ateş eder (Şekil 2).

**Araştırma sorusu.** Geçmiş isabet ve ıskalamalardan bütün kısıtlara uyan gemi yerleşimlerini çıkaran
olasılıksal bir ajan, rastgele ve hunt-target ajanlarına göre gemileri ne kadar daha az atışla bulur? Bu
fark tahta büyüdükçe (6×6 → 8×8 → 10×10) nasıl değişir?

Projede makine öğrenmesi yoktur; ajan kararını **arama, kısıt tatmini ve olasılıksal çıkarımla** verir.

## 2. İlgili çalışmalar

**Stanford CS221 Go projesi (Benjamin ve Jevning, 2013).** Rastgele, minimax (alfa-beta), sezgisel
minimax, Monte Carlo ve Monte Carlo + UCT ajanlarını 5×5, 9×9 ve 19×19 Go tahtalarında karşılaştırır.
Rastgele ajan baseline'dır; UCT en güçlü ajandır, ama 19×19'da hamle başına süre yetmez ve bir oyun 14
saati aşar. Düz minimax dallanma faktörü yüzünden yalnızca küçük tahtada çalışır. Bu projeden deney
düzenini aldık: rastgele baseline, ajanların aynı oyunda karşılaştırılması, tahta boyutuyla ölçeklenme
ve hız–kalite ödünleşimi. Go'da büyük tahtada tam aramanın imkânsızlaşması, bizde 10×10'da bütün
yerleşimleri saymanın imkânsızlaşmasına karşılık gelir.

**Stanford CS221 Trip Planner projesi (2013).** Gezi planlamayı faktör grafı / CSP olarak modeller ve
geri izlemeli arama, MRV ve yay tutarlılığıyla çözer; açgözlü baseline'ın 6 etkinliğine karşı 7
etkinlik planlar. Zaman birimi küçüldükçe alanların patlaması ve önerilen çözümün örnekleme (Gibbs)
olması, bizim 10×10'da tam sayımdan Monte Carlo'ya geçişimizle aynı gerekçeye dayanır.

**DataGenetics Amiral Battı analizi (Berry, 2011).** 10×10 tahtada (5, 4, 3, 3, 2) stratejileri
simülasyonla karşılaştırır: rastgele atış medyan 97, dama desenli hunt-target medyan 64, **olasılık
yoğunluğu** yöntemi medyan 42 atış. Olasılık yoğunluğu, kalan her gemiyi **ayrı ayrı** sayıp toplar ve
isabetleri sezgisel bir ağırlıkla işler. Bizim ajanımız bütün gemileri ve kısıtları **birlikte** çözerek
düzgün önsel altında **kesin sonsal olasılığı** hesaplar. DataGenetics yöntemini de ajan olarak yazıp
aynı tahtalarda oynattık (§7.6).

**Ders kitabı (Russell ve Norvig, AIMA 4. baskı).** PEAS ve ortam özellikleri (Bölüm 2), kısmi gözlemde
inanç durumu (Bölüm 4.4), CSP ve geri izlemeli arama (Bölüm 6), olasılıksal çıkarım ve Monte Carlo
(Bölüm 12–13).

## 3. Ortam, PEAS ve varsayımlar

| | Amiral Battı gemi bulma ajanı |
|---|---|
| **Performans ölçütü** | Bütün gemileri batırmak için gereken atış sayısı (ana ölçüt). İkincil: atış başına karar süresi, ikili maçta kazanma oranı, oracle'a uzaklık. |
| **Ortam** | `n × n` gizli tahta (6×6, 8×8, 10×10) ve kurallara uygun filo (3-2-2 / 4-3-3-2 / 5-4-3-3-2). |
| **Eyleyiciler** | Ateş edilmemiş tek bir hücreye ateş etmek. |
| **Algılayıcılar** | Atışın sonucu: ıskalama / isabet / battı; gemi battığında batan geminin hücreleri. |

Ortam **kısmen gözlemlenebilir** (gemilerin yeri gizli), **deterministik** (aynı hücreye ateş her zaman
aynı sonucu verir; belirsizlik sonucun rastgeleliğinden değil, gemilerin yerinin bilinmemesinden gelir),
**ardışık**, **statik**, **ayrık** ve **tek ajanlıdır** (rakip gemilerini başta yerleştirir, sonra bir şey
yapmaz). Ajanın **inanç durumu**, gözlemlerle çelişmeyen bütün filo yerleşimlerinin kümesi `S`'dir.

**Varsayımlar.**

1. Gemiler yatay ya da dikeydir, birbirine **değebilir**, çakışamaz (klasik kural).
2. Gemi battığında ortam batan geminin uzunluğunu ve hücrelerini bildirir.
3. Rakip gemilerini **düzgün rastgele** yerleştirir; ajan da her geçerli yerleşimi eşit olası kabul eder.
   Bu varsayımın bilerek bozulduğu durum §8.4'te denenmiştir.
4. İsabet/ıskalama bilgisi kesindir (gürültüsüz).

**Uygulama.** Oyun ortamı, ajanlar, CSP çözücü, örnekleyici ve deney altyapısı yalnızca Python standart
kütüphanesiyle yazıldı (`amiral_batti/` paketi); grafikler matplotlib, demo arayüzü Streamlit ile.
Ortamın kuralları, çözücü, olasılık hesabı ve örnekleyici otomatik testlerle doğrulanır (§12.1).

## 4. Yöntem

### 4.1 Gemi yerleşimleri bir CSP olarak

Gözlem: ıskalanan hücreler `M`, isabet alan hücreler `H`, batan gemiler `B`. Aktif isabetler (batmamış
gemilere ait isabetler) `H_a = H \ cells(B)`.

- **Değişkenler:** henüz batmamış her gemi için bir değişken `S1, S2, …` (uzunluklar büyükten küçüğe).
  Batan gemiler değişken değildir.
- **Alanlar:** `Si`'nin alanı, `li` uzunluğundaki geminin tahtaya sığan bütün konumlarıdır
  (satır, sütun, yön); `n × n` tahtada `2 · n · (n − li + 1)` konum. 10×10'da 5'lik gemi için 120,
  2'lik gemi için 180 konum vardır.
- **Kısıtlar:**

| Kod | Ad | Tür | Biçimsel |
|---|---|---|---|
| K1 | Sığma | tekli | `cells(Si) ⊆ tahta` |
| K2 | Çakışmama | ikili | `cells(Si) ∩ cells(Sj) = ∅`, her `i < j` |
| K3 | Iskalama | tekli | `cells(Si) ∩ M = ∅` |
| K4 | Batık gemi | tekli | `cells(Si) ∩ cells(B) = ∅` |
| K5 | İsabet kapsama | global | `H_a ⊆ cells(S1) ∪ … ∪ cells(Sk)` |
| K6 | Batmamışlık | tekli | `cells(Si) ⊄ H_a` (bütün hücreleri vurulmuş gemi batmış olurdu) |

Tekli kısıtlar alan oluşturulurken uygulanır (düğüm tutarlılığı); arama yalnızca K2 ve K5 ile uğraşır.
K6 gözden kaçması kolay ama önemli bir kısıttır: 3×3 tahtada iki 2'lik gemi varken A1 ve B1 isabet alıp
hiçbir gemi batmadıysa, A1-B1 tek bir gemi olamaz; demek ki A1 ile B1 **farklı gemilere** aittir.

**Örnek.** Öneri metnindeki durumda (6×6, D4 isabet, C4 ve D3 ıskalama) tekli kısıtlardan sonra
alanlar 36, 52 ve 52 konumdur; çarpımları 97.344 aday atamadır. K2, K5 ve simetri kırma uygulanınca
**4.266** farklı filo yerleşimi kalır: D4'ü 3'lük gemi sağa ya da aşağı kaplıyorsa 898'er, 2'lik gemi
sağa ya da aşağı kaplıyorsa 1.235'er yerleşim.

### 4.2 Geri izlemeli çözücü

```
ARA(atama, alanlar):
    bütün değişkenler atandıysa: K5 sağlanıyorsa çözüm; dön
    X <- MRV: kalan alanı en küçük değişken (eşitlikte uzun gemi)
    X'in alanındaki her konum p için:
        ileri kontrol: diğer alanlardan p ile çakışanları sil (K2) ve simetri sırasını uygula;
                       bir alan boşalırsa sonraki p
        kapsama budaması: kaplanmamış bir isabeti kalan hiçbir konum kaplayamıyorsa sonraki p (K5)
        ARA(atama + {X = p}, yeni alanlar)
```

- **Simetri kırma:** aynı uzunluktaki gemiler (ör. iki 2'lik gemi) birbirinin yerine geçebilir; çözücü
  onlara bir sıra koyarak her filo yerleşimini **bir kez** üretir.
- **Bit maskeleri:** her konum, kapladığı hücrelerin bitleri 1 olan bir tam sayıdır; çakışma testi tek
  bir `&` işlemidir.
- **Etkisi:** yukarıdaki örnekte ileri kontrol denenen düğüm sayısını 85.108'den 30.055'e (~%65)
  indirir, simetri kırma her yerleşimin iki kez sayılmasını önler.
- **Doğrulama:** 5×5 tahtada 25 rastgele gözlemde çözücünün bulduğu yerleşimler kısıtları doğrudan sınayan
  kaba kuvvet sayımıyla birebir aynıdır; gerçek oyunlarda her adımda gerçek yerleşim çözümler
  arasındadır.

**Ölçeklenme.** Boş tahtada tutarlı yerleşim sayısı 6×6'da **56.824** (0,01 sn'de sayılır), 8×8'de
**19.999.324** (~1,5–2,5 sn), 10×10'da **≈ 15 milyar**dır (Monte Carlo tahmini; tam sayım ~20–30 dakika
sürerdi). Tam sayımın süresi tahta büyüdükçe üstel artar (Şekil 1). Ajanın bu hesabı her atışta
yapması gerektiğinden büyük tahtada oyunun başı için örnekleme kaçınılmazdır.

![Şekil 1. Tam sayım ile Monte Carlo örneklemenin süresi (log ölçek). Tam sayım tahta büyüdükçe üstel artar; Monte Carlo (N = 1.000) bütün boyutlarda birkaç milisaniyede kalır.](../results/figures/cozucu_sure.png)

### 4.3 Hücre olasılığı

`S`, gözlemlerle tutarlı bütün filo yerleşimleri (CSP çözümleri) olsun. Bir `h` hücresinin gemi içerme
olasılığı:

```
P(h) = |{ s ∈ S : h, s'deki bir geminin hücresi }| / |S|
```

**Neden doğru?** Önsel dağılım bütün geçerli yerleşimler üzerinde düzgündür (tahta üretimimiz de
böyledir). Ortam deterministik olduğundan bir yerleşimin gözlemleri üretme olasılığı ya 1 (tutarlı) ya
0'dır. Bayes kuralıyla sonsal dağılım `S` üzerinde düzgündür ve `P(h)` bu sonsal dağılımın **kesin
marjinal olasılığıdır**.

Özellikler (testlerle doğrulanır): ıskalanan ve batık hücrelerde `P = 0`, aktif isabetlerde `P = 1`;
olasılıkların toplamı batmamış gemilerin toplam uzunluğuna eşittir (beklenen değerin doğrusallığı);
gerçek bir gemi hücresinin olasılığı hiçbir zaman 0 olmaz.

Hesap, çözümleri bellekte tutmadan yapılır: çözücü yerleşimleri tek tek üretir, her yerleşimde gemi
hücrelerinin sayaçları bir artırılır. Sayaçlar tam sayı olduğundan olasılıklar kesin kesir olarak da
alınabilir; 3×3 ve 4×4 tahtalarda elle hesaplanan yedi örnek testlerde birebir karşılaştırılır. Örneğin
3×3 tahtada tek 2'lik gemi varken köşe 2/12, kenar ortası 3/12, merkez 4/12 olasılık alır; merkez
ıskalanınca kalan 8 konumda her hücre 1/4 olur.

![Şekil 2. Öneri örneği: CSP ile bulunan bütün yerleşimlerden hücre olasılıkları. (a) boş tahta, (b) D4 isabet, C4 ve D3 ıskalama: E4 ve D5 eşit, (c) F4 de ıskalama: D5 öne geçer.](../results/figures/olasilik_haritalari_6x6.png)

### 4.4 Düzgün Monte Carlo örnekleme

8×8 ve 10×10'da oyunun başında yerleşimler sayılamaz. Bu turlarda ajan gözlemlerle tutarlı
yerleşimlerden **N = 1.000 düzgün dağılımlı örnek** çeker ve `P(h)`'yi örneklerdeki orandan tahmin eder.
Örneklerin düzgün olması şarttır: geri izlemeli aramayı rastgele sırayla çalıştırıp ilk çözümü almak,
az çözümü olan dallardaki yerleşimleri fazla seçer.

- **Aktif isabet yokken:** her gemi kendi alanından bağımsız ve eşit olasılıkla seçilir; gemiler
  çakışırsa örnek atılır (reddetmeli örnekleme). Kabul edilen örnekler tam olarak düzgündür.
- **Aktif isabet varken (isabet kapsamalı örnekleme):** rastgele gemilerin isabetleri kaplama şansı her
  yeni isabetle hızla düşer. Bu yüzden her tutarlı yerleşim iki parçaya ayrılır: isabetlere değen
  gemiler (kapsama `π`) ve hiçbir isabete değmeyen serbest gemiler. Bütün kapsamalar küçük bir aramayla
  sayılır; bir kapsama, serbest gemilerin alan boyutlarının çarpımı `B(π) = Π |D'_j|` ile orantılı
  olasılıkla seçilir; serbest gemiler kendi alanlarından eşit olasılıkla seçilir, çakışırlarsa örnek
  atılır. Bir yerleşimin üretilme olasılığı `B(π)/ΣB · Π 1/|D'_j| = 1/ΣB`, yani bütün tutarlı
  yerleşimler için aynıdır.

**Doğruluk ve hız.** Düzgünlük ki-kare testiyle sınanır (3×3'te 36 yerleşim, 36.000 örnek: reddedilmez).
6×6'da gerçek oyunlardan 229 konumda N = 1.000 ile ortalama en büyük olasılık hatası 0,025'tir ve hata
1/√N hızında düşer. 10×10'da 1.000 örnekli bir harita 4–6 ms sürer. Projenin ilk sürümünde yalnızca bir
isabeti garanti eden bir örnekleyici vardı; onun kabul oranı aktif isabet sayısıyla çöküyordu (5 ve daha
çok isabette %0,6). Yeni yöntemde kabul oranı isabet sayısıyla düşmüyor (%58–72) ve istenen 1.000 örneğe
ulaşılamayan tur kalmadı.

### 4.5 Olasılıksal ajan

Her turda:

| Adım | Koşul | Yöntem |
|---|---|---|
| 1 | Alanların çarpımı ≤ 400.000 | **Tam sayım** (CSP, kesin olasılık) |
| 2 | Aksi hâlde | **Monte Carlo**, 1.000 düzgün örnek |
| 3 | Örnekleyici bütçede yeterli örnek bulamazsa | Son çare: bağımsız gemi yoğunluğu |

Ajan ateş edilmemiş hücreler arasında **olasılığı en yüksek** olana ateş eder (eşitlikte tohumlu rastgele
seçim). Hunt ve target modları ayrıca yazılmamıştır: isabet yokken olasılık tahtanın ortasında
yoğunlaşır, isabet gelince K5 yüzünden isabetin komşuları kendiliğinden öne çıkar, gemi batınca K4 o
hücreleri kapatır. Boş tahtanın haritası her oyunda aynıdır; bir kez (6×6'da tam sayımla, büyük
tahtada 50.000 örnekle) hesaplanıp saklanır. 6×6'da her tur tam sayımdır; 8×8 ve 10×10'da oyunun başı
Monte Carlo ile, yerleşim sayısı düşünce devamı tam sayımla oynanır. Son çare yöntemine ana deneyde hiç
düşülmedi.

Bu kural **açgözlüdür**: bir sonraki atışın isabet olasılığını en büyükler, toplam atış sayısını en
küçüklemeyi garanti etmez. Daha ileriye bakan iki kural §8.3'te denenmiştir.

### 4.6 Karşılaştırılan ajanlar

| Ajan | Nasıl çalışır | Rolü |
|---|---|---|
| Rastgele | Ateş edilmemiş hücrelerden düzgün rastgele | Alt sınır |
| Hunt-target (klasik) | İsabete kadar rastgele; isabetten sonra komşuları yığından dener | Baseline |
| + dama deseni | Arama modunda yalnızca (satır + sütun) çift hücreler | Baseline |
| + dama + batan gemi | Ek olarak batan gemi bilgisiyle hedef yığınını temizler | **En güçlü baseline** |
| **Olasılıksal ajan** | CSP + hücre olasılığı (tam sayım / Monte Carlo) | Ana yöntem |
| Oracle | Olasılıksal ajanla aynı arama; bir gemiye ilk isabette geminin yeri açıklanır | Üst sınır |
| DataGenetics yoğunluğu | Gemiler ayrı sayılır, isabetlere ağırlık verilir | Karşılaştırma (§7.6) |

Oracle gemileri yine kendisi bulmak zorundadır; yalnızca bitirme kısmı hilelidir. Bu yüzden oracle'ın
atış sayısı, arama sırasındaki ıskalamalar ile gemi hücrelerinin toplamıdır ve ana yöntemin ulaşabileceği
en iyi değere yakın bir üst sınırdır.

## 5. Olasılıksal ajan bir oyunda, adım adım

Şekil 3, ana deneyin 6×6 tahtalarından olasılıksal ajanın **medyan atışla (18)** bitirdiği ilk oyunu
gösterir (tahta `2026:6x6:6`; gerçek yerleşim: 3'lük A2-C2, 2'lik A1-B1 ve B4-C4). Oyun ana deneydekiyle
aynı tohumlarla yeniden oynatıldı; bütün kararların tablosu `results/game_walkthrough.md` dosyasındadır.

![Şekil 3. Olasılıksal ajan bir 6×6 oyunda. Hücredeki sayı ajanın o anda hesapladığı gemi olasılığı; siyah çerçeve ajanın ateş ettiği hücre.](../results/figures/oyun_adim_adim.png)

| # | Durum | Tutarlı yerleşim | Atış | P(seçilen) | Sonuç | Açıklama |
|---:|---|---:|---|---:|---|---|
| 1 | arama | 56.824 | C4 | 0,242 | isabet | Boş tahtada en olası dört merkez hücreden biri (eşitlikte rastgele). |
| 2 | hedef | 13.768 | C3 | 0,386 | ıskalama | İsabetin dört komşusu öne çıkar (0,38–0,39). |
| 3 | hedef | 8.448 | B4 | 0,495 | battı | C3 ıskalanınca kalan komşular 0,50'ye yükselir; B4-C4 2'lik gemisi batar. |
| 4–10 | arama | 1.488 → 257 | D5, D2, E4, F3, E1, A5, C6 | 0,22–0,36 | ıskalama | Yedi arama ıskalaması; her ıskalama yerleşim sayısını ~%25 azaltır. |
| 11 | arama | 164 | A2 | 0,445 | isabet | 3'lük gemi bulunur. |
| 12 | hedef | 73 | A3 | 0,658 | ıskalama | Dikey uzanma daha olası görünür ama ıskalanır. |
| 13–14 | hedef | 25 → 18 | B2, C2 | 0,88, 0,94 | isabet, battı | Yatay A2-C2 batar. |
| 15–17 | arama | 17 → 11 | E6, F5, B1 | 0,18–0,21 | 2 ıskalama, isabet | Son 2'lik gemi aranır; olasılıklar düşük ve birbirine yakındır. |
| 18 | hedef | 2 | A1 | 0,500 | battı | İki yerleşim kalır (A1-B1 ya da B1-C1); ajan yazı tura atar ve kazanır. |

Bu oyun ajanın davranışını özetler: **hedefleme kısa ve isabetlidir** (18 atışın 6'sı hedef modunda,
bunların yalnızca 2'si ıskalama); zaman **arama** turlarında harcanır (12 arama atışının 9'u ıskalama),
özellikle son küçük gemiyi ararken. Olasılıklar hiçbir sezgisel kural olmadan, yalnızca tutarlı
yerleşimlerin sayımından çıkar: 12. atıştaki A3 tercihi (0,66) de bir kural değil, A3'ü kaplayan tutarlı
yerleşimlerin sayıca çok olmasının sonucudur; bu kez yanlış çıkar ve iki atış sonra yatay gemi batar.

**10×10'da yöntem geçişi.** Aynı işlemle seçilen medyan bir 10×10 oyununda (tahta `2026:10x10:14`, 44
atış) ilk 20 karar Monte Carlo ile verildi: ilk atış 50.000 örnekli boş tahta haritasıyla, sonrakiler
1.000 örnekle. 5'lik ve 4'lük gemi battıktan sonra 21. atışta tutarlı yerleşim sayısı 3.545'e indi ve
ajan **tam sayıma** geçti; kalan 24 karar kesin olasılıkla verildi.

## 6. Deney düzeni ve metrikler

| | |
|---|---|
| Tahtalar | 6×6 (3, 2, 2) · 8×8 (4, 3, 3, 2) · 10×10 (5, 4, 3, 3, 2) |
| Oyun | Her tahta boyutunda **1.000 tahta**; **bütün ajanlar aynı tahtalarda** (eşleştirilmiş tasarım) |
| Tahta üretimi | Düzgün dağılımlı reddetmeli örnekleme, tohum `2026:<tahta>:<i>`; aynı tohum her bilgisayarda aynı tahta |
| Ajan rastgeleliği | Her oyunda `tahta_tohumu:ajan_adı` ile yeniden tohumlanır; tek bir oyun bile tekrar üretilebilir |
| Çalıştırma | Paralel işçilerle; sonuçlar sıralı çalıştırmayla birebir aynı (testle doğrulandı) |

Metrikler:

- **M1 Atış sayısı (ana ölçüt):** ortalama ± %95 güven aralığı, medyan, yüzdelikler, tamamlanma eğrisi.
- **M2 Karar süresi:** yalnızca ajanın seçim çağrısı; atış başına ortalama ms.
- **M3 Oracle'a uzaklık:** `kapatılan fark = (baseline − yöntem) / (baseline − oracle)`. Baseline olarak
  **en güçlü baseline** alınır, böylece yöntemin katkısı abartılmaz.
- **M4 Kazanma oranı:** iki ajan ayrı tahtalarda sırayla birer atış yapar, bütün gemileri önce batıran
  kazanır. İlk başlayan avantajlı olduğundan her eşleşme rövanşla (tahtalar ve başlama sırası
  değişerek) iki kez oynanır.

## 7. Sonuçlar

### 7.1 Atış sayısı

| Ajan | 6×6 | 8×8 | 10×10 |
|---|---:|---:|---:|
| Rastgele | 32,26 ± 0,23 (33) | 59,98 ± 0,26 (61) | 95,27 ± 0,30 (97) |
| Hunt-target (klasik) | 23,96 ± 0,33 (24) | 42,23 ± 0,53 (42) | 66,17 ± 0,79 (66) |
| + dama deseni | 22,21 ± 0,25 (23) | 39,73 ± 0,39 (41) | 60,53 ± 0,54 (62) |
| + dama + batan gemi (en güçlü baseline) | 20,22 ± 0,24 (21) | 35,48 ± 0,36 (36) | 53,73 ± 0,53 (55) |
| **Olasılıksal ajan** | **18,03 ± 0,23 (18)** | **29,06 ± 0,37 (29)** | **45,01 ± 0,57 (44)** |
| Oracle (üst sınır) | 16,54 ± 0,25 (16) | 27,36 ± 0,41 (27) | 42,48 ± 0,60 (42) |

*Ortalama ± %95 güven aralığı (medyan); 1.000 oyun; düşük daha iyi.*

![Şekil 4. Ana deney: bütün ajanlar aynı 1.000 tahtada, ortalama atış sayısı.](../results/figures/ana_ortalama_atis.png)

**Ortamın doğrulanması.** 10×10'da rastgele ajanın medyanı 97, dama desenli klasik hunt-target'ın
medyanı 62'dir; DataGenetics'te bu değerler 97 ve 64'tür. Rastgele oyunların %16,4'ü 100 atışın
tamamını gerektirir (DataGenetics: %17). Ortamımız ve baseline'larımız literatürle tutarlıdır.

| Ölçüt | 6×6 | 8×8 | 10×10 |
|---|---:|---:|---:|
| En güçlü baseline'a göre tasarruf | 2,19 atış (%10,8) | 6,42 atış (%18,1) | 8,73 atış (%16,2) |
| Rastgele ajana göre tasarruf | %44,1 | %51,5 | %52,8 |
| Aynı tahtada en güçlü baseline'dan iyi / eşit / kötü | %63,6 / %6,6 / %29,8 | %76,2 / %3,9 / %19,9 | %74,3 / %2,3 / %23,4 |
| **Kapatılan fark (en güçlü baseline → oracle)** | **%60** | **%79** | **%78** |

![Şekil 5. Tamamlanma eğrisi: k atış içinde biten oyunların oranı. Olasılıksal ajanın eğrisi bütün aralıkta baseline'ların solundadır.](../results/figures/ana_tamamlanma.png)

### 7.2 Karşılaştırmalı yorum

1. **Araştırma sorusunun cevabı.** Gözlemlerle tutarlı yerleşimlerden olasılık çıkaran ajan, üç tahtanın
   hepsinde bütün baseline'lardan anlamlı biçimde daha az atış yapıyor (güven aralıkları örtüşmüyor).
   Mutlak fark tahta büyüdükçe artıyor: en güçlü baseline'a göre 6×6'da 2,2, 8×8'de 6,4, 10×10'da 8,7
   atış. Göreli kazanç 6×6'da %11, büyük tahtalarda %16–18'dir.
2. **Kazanç nereden geliyor?** Baseline'lar arasındaki ilerleme (klasik → dama → batan gemi) her adımda
   daha fazla bilgiyi kullanmaktır: 10×10'da her biri ~6 atış kazandırır. Olasılıksal ajan bu çizgiyi
   sonuna kadar götürür: bütün gözlemleri ve kuralları birlikte kullanır. Arama modunda dama deseni yerine
   gerçek olasılığı (merkez kenardan olasıdır; ıskalamaların çevresi olasılık kaybeder), hedef modunda
   komşuları sırayla denemek yerine geminin olası yönlerini ve kalan gemi uzunluklarını hesaba katar.
3. **Oracle'a yakınlık.** Oracle aynı yöntemle aradığı için olasılıksal ajanla oracle arasındaki fark
   (10×10'da 2,5 atış, gemi başına ~0,5) yaklaşık olarak ajanın bir gemiyi bulduktan sonra batırırken
   yaptığı fazladan atışlardır. Ajan en güçlü baseline ile oracle arasındaki farkın büyük tahtalarda
   %80'ini kapatıyor: hem gemiyi bulmada hem bitirmede en iyiye yakın. 6×6'da oran daha düşüktür (%60),
   çünkü küçük tahtada en güçlü baseline da iyi oynar ve iyileştirme payı azdır.
4. **Dağılım.** Tamamlanma eğrisi bütün aralıkta baseline'ların solunda; %90'lık dilim 10×10'da 64'ten
   58'e iner. Ama **en kötü oyun** iyileşmiyor: 10×10'da olasılıksal ajanın en kötü oyunu 70 atış, en
   güçlü baseline'ınki 71. Nedeni §8'de.

### 7.3 Kazanma oranı

Olasılıksal ajanın rövanşlı 1.000 maçta kazanma oranı:

| Rakip | 6×6 | 8×8 | 10×10 |
|---|---:|---:|---:|
| Rastgele | 1,00 | 1,00 | 1,00 |
| Hunt-target (klasik) | 0,80 | 0,90 | 0,91 |
| + dama deseni | 0,77 | 0,88 | 0,88 |
| + dama + batan gemi | **0,65** | **0,78** | **0,75** |
| Oracle | 0,41 | 0,41 | 0,43 |

İlk başlayanın avantajı küçük tahtada belirgindir (olasılıksal ajan – en güçlü baseline maçlarında ilk
başlayan 6×6'da %55,1, 10×10'da %52,5 kazanır), çünkü eşit atış sayısında ilk başlayan kazanır ve küçük
tahtada eşitlik daha sıktır. Rövanşlı düzen bu avantajı dengeler.

![Şekil 6. 10×10'da ajan çiftleri arasında maç kazanma oranı (satırdaki ajanın sütundakine karşı).](../results/figures/ana_kazanma_orani.png)

### 7.4 Karar süresi ve yöntem kullanımı

| Tahta | En güçlü baseline | **Olasılıksal ajan** | Oracle |
|---|---:|---:|---:|
| 6×6 | 0,0003 ms/atış | **13,4 ms/atış** (oyun başına 0,24 sn) | 9,5 ms/atış |
| 8×8 | 0,0003 ms/atış | **26,3 ms/atış** (oyun başına 0,71 sn) | 23,2 ms/atış |
| 10×10 | 0,0003 ms/atış | **17,1 ms/atış** (oyun başına 0,49 sn) | 14,2 ms/atış |

*Tek süreç, ilk 100 tahta. En uzun tek karar 0,1–0,5 sn'dir (boş tahta haritasının bir kez hesaplandığı
ilk atış ya da büyük bir tam sayım).*

Olasılıksal ajan baseline'lardan on binlerce kat yavaştır ama bir atış yine de saniyenin çok altındadır;
insanla oynanan bir oyunda gecikme fark edilmez. 8×8'in 10×10'dan yavaş olması şaşırtıcı görünebilir:
8×8'de kararların %72'si tam sayımla verilir (10×10'da %55); tam sayım kesindir ama Monte Carlo'dan
pahalıdır. Kararların kalanı Monte Carlo ile verilir; son çare yöntemine üç tahtada da hiç düşülmedi.

### 7.5 Monte Carlo örnek sayısı

8×8 ve 10×10'da aynı 300 tahtada N ∈ {25, 50, 100, 250, 500, 1.000, 2.000} denendi. **Atış sayısı örnek
sayısından neredeyse etkilenmiyor:** N = 2.000 ile farklar −0,44 ile +1,02 atış arasında, 12
karşılaştırmadan yalnızca biri sınırda anlamlı. Nedeni: boş tahta haritası her zaman 50.000 örnekle
hesaplanır, bir isabetten sonra örnekler isabetin çevresinde toplanır ve oyunun sonu tam sayımla oynanır.
Monte Carlo'nun seçtiği hücre tam sayımın en iyi hücresinden farklı olduğunda bile gerçek olasılığı en
iyiden ortalama yalnızca 0,002 (N = 1.000) düşüktür. N = 1.000'i, ısı haritası ve oracle karşılaştırması
olasılıkların kendisini kullandığı için **doğruluk** gerekçesiyle seçtik (en kötü durum standart hatası
0,5/√N ≤ 0,016); 10×10'da 1.000 örnekli bir harita 4–6 ms sürer.

![Şekil 7. Monte Carlo örnek sayısının atış sayısına ve karar süresine etkisi.](../results/figures/ornek_sayisi.png)

### 7.6 DataGenetics yöntemiyle karşılaştırma

Ana deneyde ajanımızın 10×10 medyanı (44), DataGenetics'in olasılık yoğunluğu için bildirdiği 42'den
yüksekti. Makalenin yöntemini ajan olarak yazıp aynı 3.000'er tahtada oynattık:

| Tahta | Olasılıksal ajan: ortalama (medyan) | DataGenetics: ortalama (medyan) | Fark ± %95 GA |
|---|---:|---:|---:|
| 6×6 | 18,02 (18) | 17,98 (18) | −0,03 ± 0,15 |
| 8×8 | 29,24 (29) | 29,55 (29) | **+0,32 ± 0,26** |
| 10×10 | 44,92 (44) | 44,87 (44) | −0,05 ± 0,40 |

- **Makaledeki 42, bizim ortamımızda yöntemin kendisiyle de çıkmıyor** (medyan 44). Yani aradaki fark
  ajanımızın yönteminden değil, ortamın ayrıntılarından (tahta üretimi, kurallar, ölçüm) geliyor.
  Gemileri sırayla yerleştiren, düzgün olmayan üretim de farkı açıklamıyor.
- **Atış sayısında iki yöntem neredeyse aynı;** yalnızca 8×8'de ajanımız anlamlı biçimde iyi (0,3 atış).
  Tam sayımın yapılabildiği turlarda ayrı sayımın seçtiği hücre %78–81 olasılıkla gerçekten en olası
  hücredir; değilse bile gerçek olasılığı en iyiden yalnızca 0,01–0,02 düşüktür. Ayrı sayım
  olasılıkları doğru ölçeklemez ama hücrelerin sırasını büyük ölçüde korur; açgözlü kural da yalnızca en
  yüksek hücreye baktığı için fark atış sayısına yansımaz.
- **Dürüst sonuç:** tam olasılık hesabımız, gemileri ayrı sayan ve atış başına 30–90 kat daha hızlı olan
  yöntemden **atış sayısında** belirgin biçimde iyi değildir. Farkı **olasılıkların doğruluğundadır**:
  ısı haritası gerçek olasılıktır (ör. "D5'te gemi olma olasılığı 0,70"), ve olasılıkların kendisini
  kullanan her hesap için (oracle karşılaştırması, ileri bakış, zor rakip) gereklidir.

## 8. Hata analizi

### 8.1 Ajanların en çok zorlandığı tahtalar

Olasılıksal ajanın en çok atış yaptığı %5'lik tahtalar (her boyutta 50) incelendi.

**Zor tahta herkes için zor değil.** Olasılıksal ajanın atış sayısının aynı tahtalarda en güçlü
baseline'ınkiyle korelasyonu ~0'dır (r = 0,03 / −0,01 / 0,00); rastgele ajanla da ~0. Yalnızca aynı arama
yöntemini paylaşan oracle ile zayıf bir ilişki vardır (r = 0,33 / 0,30 / 0,18). Yani bir oyunun uzun
sürmesi büyük ölçüde tahtanın kendisinden değil, **ajanın arama yolundan** gelir: aynı tahta başka bir
arama sırasıyla kolay olabilir.

| Tahta özelliği (atış sayısıyla korelasyon) | 6×6 | 8×8 | 10×10 |
|---|---:|---:|---:|
| Bütünüyle kenardaki gemi sayısı | 0,39 | 0,23 | 0,17 |
| Kenardaki gemi hücresi sayısı | 0,39 | 0,21 | 0,13 |
| Birbirine değen gemi çifti | −0,18 | −0,03 | 0,00 |

- **Kenara yerleşmiş gemiler ajanı zorluyor.** Kenarda gemi olmayan tahtalarda 6×6'da ortalama 15,6
  atış, üç ya da daha fazla kenar gemisinde 20,9; 10×10'da 42,7'ye karşı 48,6. Neden: kenar hücreleri
  daha az yerleşimde yer aldığı için olasılık haritasında düşük olasılık alır ve **en son aranır**.
  Bu, ajanın önseli (her yerleşim eşit olası) doğru olsa bile doğru bir davranıştır: kenar gemileri
  gerçekten daha az olasıdır. Ama bir rakip bunu bilirse kullanabilir (§8.4).
- **Bitişik gemilerin belirgin bir etkisi yok.** Hunt-target ajanları birbirine değen gemilerde
  isabetleri karıştırabilir; olasılıksal ajan batan gemi bilgisi ve isabet kapsama kısıtı (K5) sayesinde
  karıştırmaz.

![Şekil 8. Zor tahtalar: kenar gemileri ve son bulunan geminin uzunluğu.](../results/figures/zor_tahtalar.png)

### 8.2 Zaman nerede kaybediliyor: son küçük gemi

En zor oyunların **tamamında** son bulunan gemi 2'lik gemidir (rastgele seçilen 200 tahtada bu oran
%52–81). 10×10'da en zor oyunlarda bu gemi ortalama 63. atışta bulunur (rastgele grupta 43,1), bulunduktan
sonra ise ~1 atışta batırılır. Yani hata **aramada**, bitirmede değil. Küçük gemi az hücre kapladığı için
son aşamada bütün hücrelerin olasılığı düşük ve birbirine yakın kalır (§5'teki oyunda 15–17. atışlarda
0,14–0,21); açgözlü "en olası hücre" kuralı bu düz haritada adeta rastgele bir taramaya dönüşür. Örneğin
10×10'un en zor tahtasında (70 atış, 53 ıskalama) 2'lik gemi 69. atışta bulundu.

### 8.3 Denenen ve benimsenmeyen iyileştirmeler

Bu bulgulara göre karar kuralına iki iyileştirme denedik. Ölçüt önceden belirlendi: bir değişiklik, açgözlü
kurala göre farkın %95 güven aralığı sıfırı dışlarsa benimsenecekti. Ölçüm ana deneyden ayrı 2.000 tahtada
(10×10) eşleştirilmiş olarak yapıldı.

| Kural | Ortalama atış (medyan) | Arama ıskalaması | Hedef ıskalaması | Fark ± %95 GA |
|---|---:|---:|---:|---:|
| Açgözlü (ana yöntem) | 44,88 (44) | 23,00 | 4,87 | – |
| Küçük gemi ağırlıklı, α = 1 | 44,45 (44) | 22,51 | 4,94 | −0,43 ± 0,51 |
| İki adım ileri bakış (her tur) | 47,98 (47) | 21,65 | 9,32 | **+3,10 ± 0,57** |
| İki adım ileri bakış (yalnızca arama) | 44,77 (44) | 22,88 | 4,89 | −0,11 ± 0,50 |

- **Küçük gemi ağırlıklı arama:** aktif isabet yokken hücre puanı `Σ_L P_L(h) · L^(−α)` yapıldı
  (`P_L(h)`: `h`'nin `L` uzunluğundaki bir gemiye ait olma olasılığı). Denenen üç α değeri de biraz daha
  az atış yaptı (0,18–0,43) ama hiçbiri anlamlı değil; etkisi varsa yarım atıştan küçüktür.
- **İki adım ileri bakış:** en olası 6 aday arasından sonraki iki atışta beklenen isabet sayısı en yüksek
  olan seçildi. Her turda kullanıldığında ajan **anlamlı biçimde kötüleşti**: arama ıskalaması azaldı ama
  hedef ıskalaması neredeyse ikiye katlandı. Olası nedeni koşullu olasılıkların örnek gürültüsüdür: az
  örneğe dayanan dallarda en büyük değer abartılır ve kural isabetin en olası komşusu yerine başka bir
  hücreye yönelir.

Sonuç: açgözlü kural korunmuştur. Son gemi sorunu, hücre puanının bu basit değişiklikleriyle belirgin
biçimde azalmıyor; muhtemelen bilgi kazancına dayalı daha derin bir arama gerekir.

### 8.4 Ek deney: zor rakip

Önerideki ek deneyde gemileri olasılıksal ajanın zor bulacağı yerlere yerleştiren bir rakip kurduk. Zor
rakip her tahta için 100 düzgün aday yerleşim çeker ve gemi hücrelerinin **ajanın boş tahta haritasındaki
olasılıkları toplamı en düşük** olanı seçer. Rakip ajanın önselini bilir ve gemileri ajanın en son
arayacağı hücrelere, kenarlara ve köşelere kaydırır. Tahtalar kurallara uygundur ama artık düzgün
dağılımlı değildir: ajanın temel varsayımı bilerek bozulur. Bütün ajanlar aynı 1.000 zor tahtada oynadı
(`experiments/adversarial_experiment.py`, `results/adversarial_summary.md`).

| Ajan | 6×6: düzgün → zor | 8×8: düzgün → zor | 10×10: düzgün → zor |
|---|---:|---:|---:|
| Rastgele | 32,26 → 32,50 | 59,98 → 59,94 | 95,27 → 95,60 |
| En güçlü baseline | 20,22 → **19,66** | 35,48 → **34,42** | 53,73 → 53,29 |
| **Olasılıksal ajan** | 18,03 → **22,11** (+4,1) | 29,06 → **33,48** (+4,4) | 45,01 → **49,50** (+4,5) |
| DataGenetics yoğunluğu | 17,95 → 21,76 (+3,8) | 29,61 → 33,75 (+4,1) | 44,82 → 49,60 (+4,8) |
| *Olasılıksal ajanın en güçlü baseline'a göre tasarrufu* | *+2,19 → −2,44 ± 0,27* | *+6,42 → +0,95 ± 0,46* | *+8,73 → +3,79 ± 0,69* |

*Ortalama atış; güven aralıkları ±0,13–0,57. Fark güven aralıkları: `results/adversarial_summary.md`.*

![Şekil 9. Zor rakip: düzgün tahtalar (açık) ve zor rakip tahtaları (koyu) üzerinde ortalama atış.](../results/figures/zor_rakip.png)

- **Zor rakip ne yapıyor?** Gemi hücrelerinin kenarda olma sayısı iki katından fazlasına çıkıyor (6×6'da
  tahta başına 3,3 → 6,7; 10×10'da 5,0 → 11,1), bütünüyle kenardaki gemi sayısı ~1,1'den ~2,8'e çıkıyor.
  Gemiler kenara yayıldığı için birbirine değen gemi çifti de azalıyor (6×6'da 0,72 → 0,36).
- **Olasılıksal ajan her tahtada ~4,5 atış kötüleşiyor** (%10–23); aynı önseli kullanan DataGenetics
  yöntemi de aynı ölçüde. Rastgele ajan etkilenmiyor (beklenen: yerleşimden bağımsızdır). En güçlü
  baseline ise biraz **iyileşiyor** (6×6 ve 8×8'de anlamlı): dama deseni merkezi kayırmaz, ve birbirine
  değen gemilerin azalması hunt-target'ın isabetleri karıştırmasını azaltır.
- **Üstünlük küçük tahtada tersine dönüyor.** Zor rakip tahtalarında olasılıksal ajan en güçlü
  baseline'dan 6×6'da 2,4 atış **kötü** (tahtaların %65'inde), 8×8'de ancak 1 atış, 10×10'da 3,8 atış
  iyidir (düzgün tahtalarda 2,2 / 6,4 / 8,7).
- **Yorum.** Ajanın kazancının iki kaynağı var: (i) **arama**da yerleşim önselini bilmek (merkez kenardan
  olasıdır) ve (ii) **hedefleme**de kısıtları birlikte kullanmak. Önseli bilen bir rakip (i)'yi tersine
  çevirir: ajan gemilerin bulunduğu kenar hücrelerine en son bakar. Küçük tahtada kazancın çoğu
  (i)'den geldiği için üstünlük kaybolur; büyük tahtada (ii) sayesinde ajan hâlâ öndedir. Bu, §8.1'deki
  "kenar gemileri ajanı zorluyor" bulgusunu doğrudan doğrular ve ajanın en önemli varsayımının
  (rakip düzgün rastgele yerleştirir) kırılganlığını gösterir.
- **Sınır.** Bu rakip ajanın önselini tam olarak bilen, en kötü durumu temsil eden bir rakiptir. İnsan
  rakiplerin yerleştirme alışkanlıkları farklıdır; ajan önseli bu alışkanlıklara göre güncelleyerek
  (ör. oyunlar boyunca gözlenen yerleşimlerden) kendini savunabilir. Kural ve sayım aynı kalır, yalnızca
  yerleşimlerin ağırlıkları değişir.

## 9. Etik değerlendirme ve sınırlılıklar

Proje bir oyun ortamında çalıştığı için doğrudan riski düşüktür. Yine de sonuçların nasıl yorumlanacağı
ve yöntemin nerelere taşınabileceği konusunda şu noktaları açıkça belirtiyoruz:

- **Gerçek arama problemlerine genelleme.** Aynı mantık (olası durumların kümesini tutup en olası yere
  bakmak) kayıp bir geminin, uçağın ya da kişinin aranmasında kullanılan Bayesçi arama kuramına benzer.
  Ama oyundaki varsayımlar gerçek dünyada geçerli değildir: algı **kesindir** (bir hücreye bakınca gemi
  varsa mutlaka görülür), hedefler **hareket etmez**, her bakışın maliyeti **eşittir** ve önsel dağılım
  **tam olarak bilinir**. Gerçek aramada sensörler kaçırır, hedefler sürüklenir, bölgelerin arama maliyeti
  farklıdır. Bu yüzden atış sayılarındaki kazanımlar gerçek aramalara doğrudan aktarılmamalıdır.
- **Önsel varsayımının kırılganlığı.** Ajanın olasılıkları ancak rakip gerçekten düzgün rastgele
  yerleştirdiğinde doğrudur. Zor rakip deneyi (§8.4), önseli bilen bir rakibin ajanın üstünlüğünü
  azaltabildiğini gösteriyor. "Olasılık" etiketi taşıyan bir çıktı, modelin varsayımları kadar güvenilirdir;
  ısı haritasındaki değerler kullanıcıya kesin bilgi gibi sunulmamalıdır.
- **Çift kullanım.** Amiral Battı bir savaş oyunudur ve hedef bulma algoritmaları askerî hedeflemede de
  kullanılabilir. Projemiz yalnızca ders kitabı yöntemlerini (CSP, Bayesçi sayım, Monte Carlo) oyuncak
  bir ortamda uygular; gerçek bir sisteme yetenek kazandıracak bir bileşen içermez.
- **Adil oyun.** Ajan, insan rakibe karşı her zaman en olası hücreyi bilir. Demoda ajana karşı oynanan
  mod eğitim amaçlıdır; çevrimiçi oyunlarda insan oyunculara karşı gizlice kullanılması hile olur.
- **Şeffaflık ve tekrar üretilebilirlik.** Bütün tahtalar ve ajan kararları sabit tohumlarla üretilir;
  her sonuç tablosu onu üreten komutla birlikte verilir ve kod herkese açık bir depodadır. Olumsuz
  sonuçları da (benimsenmeyen iyileştirmeler, DataGenetics'e göre fark olmaması, zor rakibe karşı
  kırılganlık) raporladık.
- **Sınırlılıklar.** Karar süreleri tek bir dizüstü bilgisayarda (Python 3.13, Windows) ölçüldü ve
  donanıma bağlıdır. DataGenetics makalesinin ortam ayrıntıları (tahta üretimi, ölçüm) tam bilinmediğinden
  makaleyle sayısal karşılaştırma yaklaşıktır. Kurallar (gemilerin değebilmesi, batan geminin hücrelerinin
  bildirilmesi) oyunun bazı sürümlerinden farklıdır ve sonuçlar bu kurallara bağlıdır.

## 10. Sonuç ve gelecek çalışma

Gözlemlerle tutarlı gemi yerleşimlerini CSP ile çıkarıp her hücrenin olasılığını hesaplayan bir ajan
geliştirdik. Küçük durumda tam sayım, büyük durumda kanıtlanabilir biçimde düzgün bir Monte Carlo
örnekleyici kullanan karma yöntem, 10×10'da ≈ 15 milyar yerleşimlik bir inanç durumunu atış başına
~17 ms'de işleyebiliyor. Ajan üç tahtada da en güçlü baseline'ı anlamlı biçimde geçiyor (10×10'da 53,7 →
45,0 atış), farkın büyük kısmını oracle'a kadar kapatıyor ve kazanç tahta büyüdükçe artıyor: Go
projesindeki gibi, problem büyüdükçe "akıllı" yöntemin değeri artıyor, ama tam aramanın yerini örnekleme
almak zorunda kalıyor.

Olumsuz bulgular da öğretici: tam olasılık hesabı, gemileri ayrı sayan ucuz yöntemden atış sayısında
belirgin biçimde iyi değil; en kötü oyunlar iyileşmiyor; ve ajanın üstünlüğü önsel varsayımına bağlı.

**Gelecek çalışma.**

1. **Bilgi kazancına dayalı arama:** son küçük gemiyi ararken en olası hücre yerine yerleşim kümesini en
   iyi bölen hücreyi seçmek; gürültüyü azaltmak için koşullu olasılıklar tam sayımla hesaplanmalı.
2. **Rakibe uyum:** rakibin yerleştirme alışkanlığını oyunlar boyunca öğrenip önseli güncellemek (zor
   rakibe karşı savunma).
3. **Gürültülü algı ve hareketli hedefler:** gerçek arama problemlerine yaklaşmak için olasılıksal algı
   modeli.
4. **Yerleştirme ajanı:** zor rakibi oyun kuramsal bir çerçevede (yerleştirici ile arayıcı arasında
   minimax) incelemek.

## 11. Kaynaklar

1. Stanford CS221, *Final Project Guidelines* ve örnek projeler: github.com/stanford-cs221/sample-projects
2. S. Benjamin ve C. Jevning, *Go*, Stanford CS221 final raporu, 2013.
3. Stanford CS221, *Trip Planner Final Report*, Aralık 2013.
4. N. Berry, "Battleship", DataGenetics, 2011. datagenetics.com/blog/december32011
5. S. Russell ve P. Norvig, *Artificial Intelligence: A Modern Approach*, 4. baskı, Pearson, 2020.

## 12. Ekler

### 12.1 Kod ve tekrar üretme

Kod: github.com/toprak426/amiral-batti-agent. Çekirdek paket yalnızca Python standart kütüphanesini
kullanır; testler, grafikler ve demo için `pip install -r requirements.txt`.

```bash
python -m pytest                                  # otomatik testler
python experiments/run_main_experiment.py         # ana deney: 6 ajan x 3 tahta x 1.000 oyun
python experiments/plot_main_results.py           # Şekil 4-6
python experiments/analyze_hard_boards.py         # zor tahtalar (§8.1-8.2)
python experiments/search_rule_trials.py          # denenen kurallar (§8.3)
python experiments/adversarial_experiment.py      # zor rakip (§8.4)
python experiments/datagenetics_comparison.py     # DataGenetics karşılaştırması (§7.6)
python experiments/sample_size_study.py           # örnek sayısı (§7.5)
python experiments/plot_game_walkthrough.py       # adım adım oyun (§5)
python tools/build_report.py                      # bu raporun PDF'i
```

Testler oyun kurallarını, CSP çözücünün kaba kuvvet sayımıyla tutarlılığını, elle hesaplanan olasılık
örneklerini, örnekleyicinin düzgünlüğünü, paralel ve sıralı deneylerin aynı sonucu vermesini ve demo
arayüzünün her sayfasının hatasız açılmasını sınar.

### 12.2 Demo arayüzü

```bash
streamlit run app/streamlit_app.py
```

Arayüz altı sayfadan oluşur; tahta, ajan, gemi yerleşimi (düzgün ya da zor rakip) ve görünüm ayarları
yan menüden bütün sayfalar için seçilir:

| Sayfa | Ne gösterir |
|---|---|
| Canlı oyun | Seçilen ajan tahtada 1'er, 10'ar atışla, animasyonla ya da sonuna kadar oynar; ısı haritası, ajanın son kararı (hücre, yöntem, olasılık, dayanak) ve filo durumu |
| Ajana karşı | Kullanıcı ajanın gizli tahtasına tıklayarak ateş eder, ajan da kullanıcının tahtasına; istenirse ajanın olasılık haritası görünür |
| Ajan yarışı | İki ajan ayrı tahtalarda sırayla ateş eder (maç modu) |
| Kayıt izleme | Örnek ya da yüklenen bir oyun kaydı adım adım; her adımda o anki olasılık haritası |
| Sonuçlar | Ana deneyin ve zor rakip deneyinin özeti: kartlar, grafikler, tablo |
| Hakkında | Yöntemin dört adımı, tahtalar, ajanlar ve semboller |

![Şekil 10. Demo arayüzü, Canlı oyun sayfası: olasılıksal ajan 10×10 tahtada 23 atıştan sonra. Hücrelerdeki sayılar 6.346 tutarlı yerleşimin tam sayımından gelen gemi olasılıkları; kesikli yeşil çerçeve en olası hücre, lacivert çerçeve son atış.](../results/figures/demo_canli_oyun.png)

### 12.3 Görev dağılımı

| Üye | Katkılar |
|---|---|
| Emir Mutlu | CSP modeli ve kısıtlar; geri izlemeli çözücü (MRV, ileri kontrol, simetri kırma, budama); düzgün Monte Carlo örnekleyici ve isabet kapsamalı sürümü; tam sayım–örnekleme karşılaştırması; DataGenetics karşılaştırması ve denenen arama kuralları |
| Toprak Gürsoy | Python ortamı, tahta ve oyun kuralları; ortak ajan yapısı ve oyun döngüsü; oyun kaydı ve tekrar oynatma; Streamlit demo arayüzü (ısı haritası, ajana karşı oyun, adım adım izleme) |
| Furkan Aydın | DataGenetics ve Monte Carlo incelemesi; hücre olasılığının tasarımı ve elle hesaplanan örnekler; olasılık fonksiyonu; olasılıksal ajan ve Monte Carlo'nun ajana eklenmesi; örnek sayısı deneyi |
| Recep Eray Genç | Düzgün tahta üretimi; rastgele ve hunt-target ajanları ve varyantları; baseline deneyleri; maç modu; ana deney |
| Bertuğ Has | İlgili çalışmalar, PEAS ve ortam özellikleri; deney altyapısı ve metrikler; oracle ajanı; ara sonuçlar; zor tahtaların analizi; ana deney tabloları ve grafikleri |
