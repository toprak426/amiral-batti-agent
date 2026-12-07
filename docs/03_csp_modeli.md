# Gemi yerleşimlerinin CSP olarak modellenmesi ve geri izlemeli çözücü

> Sorumlu: **Emir Mutlu** — 6. hafta: CSP incelemesi ve kısıt listesi · 7. hafta: CSP modeli ve örnek ·
> 8. hafta: 6×6'da bütün tutarlı yerleşimleri bulan geri izlemeli çözücü · 9. hafta: kısıt yayılımı,
> budama ve çözüm süreleri (§5) · 10. hafta: tutarlı yerleşim örnekleyicisi, Furkan ile (§6) ·
> 11. hafta: tam sayım ile örnekleme farkları ve süre grafiği (§7) · 12. hafta öncesi: örnekleyicinin
> yenilenmesi, isabet kapsamalı örnekleme (§6)
>
> Kod: `amiral_batti/csp/model.py`, `amiral_batti/csp/solver.py`, `amiral_batti/sampling.py` ·
> Testler: `tests/test_csp.py`, `tests/test_sampling.py`

---

## 1. Kısıt tatmini problemi (CSP) nedir? (6. hafta incelemesi)

AIMA Bölüm 6'ya göre bir CSP üç bileşenden oluşur:

- **X — değişkenler:** `X1, ..., Xn`
- **D — alanlar:** her değişkenin alabileceği değerler kümesi `Di`
- **C — kısıtlar:** değişkenlerin hangi değer birleşimlerini alabileceğini sınırlayan kurallar
  - **tekli (unary):** tek değişken (ör. "gemi ıskalanan hücreden geçemez")
  - **ikili (binary):** iki değişken (ör. "iki gemi çakışamaz")
  - **global:** çok sayıda değişken (ör. "bütün isabetleri gemiler birlikte kaplamalı")

Bir **atama**, değişkenlere değer vermektir. Hiçbir kısıtı ihlal etmeyen atama *tutarlı*,
her değişkene değer veren atama *tam* atamadır. **Çözüm = tutarlı ve tam atama.**

Temel çözüm yöntemi **geri izlemeli arama**dır: değişkenlere tek tek değer atanır, bir kısıt
ihlal edilince son atama geri alınıp başka değer denenir. Hızlandırma yöntemleri:

| Yöntem | Fikir | Bizde |
|---|---|---|
| MRV (en az kalan değer) | Önce alanı en küçük değişkeni ata ("ilk başarısız olacak olanı önce dene") | Var |
| Derece sezgiseli | Eşitlikte en çok kısıta katılan değişken | Eşitlikte uzun gemi önce |
| İleri kontrol (forward checking) | Bir atamadan sonra komşu değişkenlerin alanından tutarsız değerleri sil; bir alan boşalırsa hemen geri dön | Var |
| Yay tutarlılığı (AC-3) | Bütün ikili kısıtları yayarak alanları buda | Gerek görülmedi (ileri kontrol + kapsama budaması yeterli) |
| Simetri kırma | Birbirinin yerine geçebilen değişkenlerin eşdeğer atamalarını tek sefer üret | Var (özdeş gemiler) |

Bizim problemimizde amaç **tek bir çözüm değil, bütün çözümleri** bulmaktır, çünkü hücre
olasılıkları çözümlerin sayılmasıyla hesaplanır (bkz. `04_olasilik_yontemi.md`).

---

## 2. Amiral Battı'nın kısıtları (6. hafta)

| Kod | Ad | Tür | Açıklama |
|---|---|---|---|
| **K1** | Sığma | tekli | Gemi tahtanın dışına taşmaz. |
| **K2** | Çakışmama | ikili | İki gemi aynı hücreyi paylaşmaz. (Değebilirler.) |
| **K3** | Iskalama | tekli | Gemi ıskalanan hiçbir hücreden geçmez. |
| **K4** | Batık gemi | tekli | Batan geminin yeri bellidir (ortam bildirir); değişken değildir, hücrelerine başka gemi giremez. |
| **K5** | İsabet kapsama | global | Batmamış gemilere ait **her isabet hücresi** en az bir gemi tarafından kaplanır. |
| **K6** | Batmamışlık | tekli | Batmamış bir geminin **bütün** hücreleri isabet almış olamaz — öyle olsaydı ortam "battı" derdi. |

K6 gözden kaçması kolay ama önemli bir kısıttır. Örnek: 3×3 tahtada iki 2'lik gemi var,
A1 ve B1 isabet aldı, hiçbir gemi batmadı. A1-B1 tek bir gemi olsaydı batmış olurdu; demek ki
A1 ile B1 **farklı gemilere** aittir (bu örnek `tests/test_probability.py` içinde Örnek 5'tir).

---

## 3. CSP modeli (7. hafta)

Gözlem: ıskalanan hücreler `M`, isabet alan hücreler `H`, batan gemiler `B` (hücreleri `cells(B)`).
Aktif isabetler: `H_a = H \ cells(B)`.

**Değişkenler.** Henüz batmamış her gemi için bir değişken: `S1, S2, ...` (uzunluklar büyükten küçüğe).
Batan gemiler değişken değildir.

**Alanlar.** `Si`'nin alanı, `li` uzunluğundaki geminin tahtaya sığan bütün konumlarıdır:
`(satır, sütun, yön)`. `n × n` tahtada `2 · n · (n − li + 1)` konum vardır:

| Tahta | Uzunluk 5 | 4 | 3 | 2 |
|---|---:|---:|---:|---:|
| 6×6 | — | — | 48 | 60 |
| 8×8 | — | 80 | 96 | 112 |
| 10×10 | 120 | 140 | 160 | 180 |

Tekli kısıtlar (K1, K3, K4, K6) alan oluşturulurken uygulanır (**düğüm tutarlılığı**); arama
yalnızca ikili ve global kısıtlarla uğraşır.

**Kısıtlar (biçimsel).**

```
K1  cells(Si) ⊆ tahta                                  (alan tanımı)
K2  cells(Si) ∩ cells(Sj) = ∅          her i < j için
K3  cells(Si) ∩ M = ∅
K4  cells(Si) ∩ cells(B) = ∅
K5  H_a ⊆ cells(S1) ∪ ... ∪ cells(Sk)
K6  cells(Si) ⊄ H_a
```

### Örnek: öneri metnindeki durum (6×6, gemiler 3-2-2)

Gözlem: **D4 isabet**, **C4** ve **D3** ıskalama.

```
     A B C D E F
  1  . . . . . .
  2  . . . . . .
  3  . . . o . .        o = ıskalama
  4  . . o X . .        X = isabet
  5  . . . . . .
  6  . . . . . .
```

| Değişken | Uzunluk | Alan (kısıtlardan önce) | Alan (K1, K3, K4, K6 sonrası) |
|---|---:|---:|---:|
| S1 | 3 | 48 | 36 |
| S2 | 2 | 60 | 52 |
| S3 | 2 | 60 | 52 |

Alanların çarpımı 36 · 52 · 52 = **97.344** aday atamadır. K2 (çakışmama), K5 (D4 kaplanmalı) ve
simetri kırma uygulanınca **4.266** farklı filo yerleşimi kalır. D4'ü kaplayan gemi dört şekilde olabilir:

| D4'ü kaplayan gemi | Yerleşim sayısı |
|---|---:|
| 3'lük gemi **D4-F4** (sağa) | 898 |
| 3'lük gemi **D4-D6** (aşağı) | 898 |
| 2'lik gemi **D4-E4** (sağa) | 1.235 |
| 2'lik gemi **D4-D5** (aşağı) | 1.235 |
| **Toplam** | **4.266** |

C4 ve D3 ıskalama olduğu için gemi sola ya da yukarı uzanamaz; ajan, önerideki gibi geminin
"yalnızca sağa (E4) ya da aşağı (D5)" uzanabileceğini kendiliğinden çıkarır. Durum köşegene göre
simetrik olduğundan `P(E4) = P(D5) = 1226/2133 ≈ 0,575` çıkar. F4 de ıskalama olursa yatay 3'lük
gemi imkânsızlaşır ve `P(D5) ≈ 0,70 > P(E4) ≈ 0,45` olur (bkz. `results/figures/olasilik_haritalari_6x6.png`).

Kendiniz denemek için:

```bash
python -m amiral_batti csp --config 6x6 --hit D4 --miss C4 D3
python -m amiral_batti csp --config 6x6 --hit D4 --miss C4 D3 F4
```

### Özdeş gemiler ve simetri

6×6'daki iki 2'lik gemi birbirinin yerine geçebilir: `S2 = A1-B1, S3 = E5-E6` ile
`S2 = E5-E6, S3 = A1-B1` **aynı filo yerleşimidir**. Simetri kırma olmadan her yerleşim `k!`
kez (k özdeş gemi) sayılır. Bu oranları değiştirmez ama işi büyütür. Çözücü, aynı uzunluktaki
gemilere "küçük numaralı değişken, küçük numaralı konum" sırası koyarak her yerleşimi bir kez üretir.

---

## 4. Geri izlemeli çözücü (8. hafta)

```
ARA(atama, alanlar, dolu_hücreler):
    eğer bütün değişkenler atandıysa:
        K5 sağlanıyorsa -> çözüm
        dön
    X <- MRV: kalan alanı en küçük değişken (eşitlikte uzun gemi)
    X'in alanındaki her konum p için:
        ileri kontrol: diğer değişkenlerin alanından p ile çakışanları sil (K2)
                       ve simetri sırasını uygula; bir alan boşalırsa -> sonraki p
        kapsama budaması: kaplanmamış bir isabeti kalan hiçbir konum kaplayamıyorsa -> sonraki p (K5)
        ARA(atama + {X = p}, yeni alanlar, dolu_hücreler ∪ cells(p))
```

**Uygulama ayrıntıları**

- **Bit maskeleri:** her konum, kapladığı hücrelerin bitleri 1 olan bir tam sayıdır
  (`(r, c)` → bit `r·n + c`). Çakışma testi tek bir `&` işlemidir.
- **İki arayüz:** `solutions()` çözümleri tek tek üretir (bellekte tutmaz), `count()` son
  değişkende çözümleri üretmeden sayar (8×8'de ~8 milyon yerleşim/sn).
- `forward_checking`, `use_mrv`, `symmetry_breaking` seçenekleri kapatılabilir; aşağıdaki
  karşılaştırma bu sayede yapılmıştır.

**Yöntemlerin etkisi** (6×6, D4 isabet, C4 ve D3 ıskalama; `python experiments/count_layouts.py`):

| Yöntem | Bulunan çözüm | Denenen düğüm | Süre |
|---|---:|---:|---:|
| Düz geri izleme | 8.532 (her yerleşim 2 kez) | 85.108 | ~110 ms |
| + simetri kırma | 4.266 | 85.108 | ~90 ms |
| + ileri kontrol | 4.266 | 30.055 | ~60 ms |
| + MRV (tam yöntem) | 4.266 | 30.055 | ~60 ms |

İleri kontrol denenen düğüm sayısını ~%65 azaltır. Bu örnekte MRV ek kazanç sağlamaz çünkü
statik sıra (uzun gemi önce) zaten en küçük alanlı değişkeni seçmektedir.

**Boş tahtada yerleşim sayısı** (`results/layout_counts.md`):

| Tahta | Tam sayım (CSP) | Süre | Monte Carlo tahmini |
|---|---:|---:|---:|
| 6×6 (3, 2, 2) | **56.824** | 0,01 sn | 56.841 ± 127 |
| 8×8 (4, 3, 3, 2) | **19.999.324** | ~2,5 sn | 20.036.085 ± 63.948 |
| 10×10 (5, 4, 3, 3, 2) | pratikte imkânsız | ~30 dk (tahmini) | **≈ 15 milyar** |

Bu tablo öneri metnindeki "10×10'da yerleşim sayısı milyarlar düzeyine çıkar" iddiasını sayısal
olarak doğrular. Olasılıksal ajan bu hesabı her atışta yapacağından 8×8 ve 10×10'da Monte Carlo
örnekleme kullanılır (§6).

**Doğrulama** (`tests/test_csp.py`)

- 5×5 tahtada 25 rastgele gözlem için çözücünün bulduğu çözümler, kısıtları doğrudan sınayan
  **kaba kuvvet** sayımıyla birebir aynıdır.
- Bütün seçenek birleşimleri (simetri / ileri kontrol / MRV açık-kapalı) aynı yerleşimleri verir.
- Gerçek oyunlar sırasında her adımda **gerçek gemi yerleşimi mutlaka bulunan çözümler arasındadır**.
- 6×6 boş tahtada 56.824 yerleşim; simetri kırma kapalıyken tam 2 katı (113.648).

**Kullanım**

```python
from amiral_batti.csp import BattleshipCSP, BacktrackingSolver

csp = BattleshipCSP.from_observation(oyun.observation)   # ya da BattleshipCSP(6, (3, 2, 2), misses=..., hits=...)
print(csp.describe())
cozucu = BacktrackingSolver(csp)
for yerlesim in cozucu.solutions():      # her biri (S1, S2, S3) konumları
    ...
print(cozucu.stats)                      # düğüm, budama, çözüm sayısı, süre
```

---

## 5. Kısıt yayılımı, budama ve çözüm süreleri (9. hafta)

> Sorumlu: **Emir Mutlu** · Betik: `experiments/solver_timing.py` · Sonuç: `results/solver_timing.md`

Çözücüdeki hızlandırmalar: **ileri kontrol** (bir gemi yerleşince diğer gemilerin alanlarından
çakışan konumlar hemen silinir, K2), **isabet kapsama budaması** (kaplanmamış bir isabeti kalan hiçbir
konum kaplayamıyorsa dal kesilir, K5), **MRV** ve **simetri kırma**; çakışma testi bit maskesiyle tek
işlemdir. Etkisi §4'teki tabloda: denenen durum 85.108 → 30.055.

Boş tahtada ölçülen süreler (tek süreç):

| Tahta ve filo | Tutarlı yerleşim | Sayım | Bütün yerleşimleri listeleme |
|---|---:|---:|---:|
| 6×6 (3, 2, 2) | 56.824 | 0,010 sn | 0,106 sn |
| 8×8 (4, 3, 3, 2) | 19.999.324 | 1,46 sn | (çok büyük) |
| 10×10 (5, 4, 3, 3, 2) | ≈ 15 milyar | ≈ 18 dk (tahmin) | – |

Oyun sırasında ise yerleşim sayısı hızla düşer: 6×6'da gerçek oyunlardan alınan 229 konumda tam
sayım ortalama **31 ms** sürdü (`results/sampling_vs_exact.md`).

## 6. Gözlemlerle tutarlı rastgele yerleşim örnekleyicisi (10. hafta)

> Sorumlular: **Emir Mutlu** (örnekleyici), **Furkan Aydın** (ajana eklenmesi, `docs/04` §5) ·
> Kod: `amiral_batti/sampling.py` · Testler: `tests/test_sampling.py`

**Sorun.** Geri izlemeli aramayı rastgele değer sırasıyla çalıştırıp ilk çözümü almak düzgün
dağılımlı örnek **vermez**: az çözümü olan dallardaki yerleşimler fazla seçilir. Olasılık tahmini
için örneklerin bütün tutarlı yerleşimler üzerinde **eşit olasılıklı** olması gerekir.

**Yöntem 1: reddetmeli örnekleme (aktif isabet yokken).** Her gemi kendi alanından (K1, K3, K4, K6
uygulanmış konumlar) bağımsız ve eşit olasılıkla seçilir; gemiler çakışırsa örnek atılır. Öneri
dağılımı alanların çarpımı üzerinde düzgün olduğundan, kabul edilen örnekler tutarlı yerleşimler
üzerinde **tam olarak düzgündür**. Boş 10×10'da kabul oranı ~%39.

**Yöntem 2: isabet kapsamalı reddetmeli örnekleme (aktif isabet varken).** Rastgele seçilen
gemilerin isabetleri kaplama şansı düşüktür ve her yeni isabetle hızla azalır. Bu yüzden her tutarlı
yerleşim tek biçimde iki parçaya ayrılır: isabetlere değen gemiler (**kapsama** `π`: bütün aktif
isabetleri kaplayan, birbiriyle çakışmayan gemi–konum atamaları) ve hiçbir isabete değmeyen
**serbest** gemiler.

1. Bütün kapsamalar küçük bir aramayla sayılır: isabetler en az konumla kaplanandan başlayarak
   sırayla ele alınır; henüz kaplanmamış her isabet için onu kaplayabilen her (kullanılmamış gemi,
   önceki seçimlerle çakışmayan konum) seçeneği denenir.
2. Bir kapsama `π`, serbest gemilerin alan boyutlarının çarpımı `B(π) = Π |D_j'|` ile orantılı
   olasılıkla seçilir (`D_j'`: `j` gemisinin hiçbir isabete değmeyen konumları).
3. Serbest gemiler `D_j'` içinden bağımsız ve eşit olasılıkla seçilir; çakışırlarsa (K2) örnek atılır.

Bir yerleşimin üretilme olasılığı `B(π)/ΣB · Π 1/|D_j'| = 1/ΣB` olur: bütün tutarlı yerleşimler için
aynıdır, yani kabul edilen örnekler **tam olarak düzgündür**. Kabul oranı yalnızca serbest gemilerin
birbiriyle çakışma oranına bağlıdır, isabet sayısıyla düşmez. Kapsama sayısı 20.000'i aşacaksa (çok
sayıda dağınık isabet) isabetlerin yalnızca bir kısmı bu yolla kaplanır, kalanların kaplanması örnekten
sonra denetlenir. Örnekler yine tam düzgündür ama kabul oranı düşer. Ajanın gerçek oyunlarında bu
sınıra nadiren ulaşılır: 10×10'da ana deneyin ilk 100 oyunundaki 962 isabetli Monte Carlo turunun 4'ünde
(4–5 aktif isabet), 8×8'de hiç. Bu turlarda da istenen 1.000 örnek çekildi.

**İlk sürüm ve neden değişti (12. hafta öncesi iyileştirme).** 10. haftadaki ilk sürüm ("çapalı"
örnekleme) yalnızca bir isabeti garanti ediyordu: o isabeti kaplayan bir gemi seçiliyor, diğer
gemiler rastgele konuyor ve kalan isabetlerin rastlantıyla kaplanması bekleniyordu. Bu da tam
düzgündü, ama gerçek 10×10 oyunlarında kabul oranı aktif isabet sayısıyla hızla düştü; bazı turlarda
istenen 1.000 örneğe ulaşılamadı ve ajan son çare yöntemine düştü. İki yöntem aynı gözlemlerde
karşılaştırıldı (`experiments/compare_samplers.py`, `results/sampler_comparison.md`):

| Aktif isabet | Tur | Kabul oranı (eski → yeni) | Süre, ms (eski → yeni) | 1.000 örneğe ulaşılamayan tur (eski → yeni) |
|---|---:|---:|---:|---:|
| 1 | 392 | %35,6 → %57,5 | 4,7 → 3,5 | 0 → 0 |
| 2 | 267 | %22,0 → %62,3 | 9,1 → 3,3 | 0 → 0 |
| 3 | 177 | %13,9 → %65,3 | 18,1 → 3,7 | 2 → 0 |
| 4 | 96 | %11,8 → %65,8 | 28,2 → 5,2 | 2 → 0 |
| 5+ | 30 | %0,6 → %72,3 | 206,5 → 9,1 | 18 → 0 |

*10×10, ana deneyin ilk 100 oyununda Monte Carlo ile karar verilen ve aktif isabet bulunan 962 tur;
iki yöntem aynı gözlemden 1.000 örnek ister (deneme bütçesi 200.000).* 8×8'de de görünüm aynı (396
tur; eski yöntemde 5 turda 1.000 örneğe ulaşılamadı, yenisinde hiç). Eski yöntemde kabul oranı her
yeni isabetle kabaca yarıya iniyor; yenisinde isabet sayısıyla düşmüyor. Ana deneyde 10×10'da son
çare yöntemine düşülen karar sayısı 8.892'de 3'ten 8.915'te 0'a indi (`docs/08` §4).

**Doğruluk (6×6'da tam sonuçla karşılaştırma, `results/sampling_vs_exact.md`):**

- *Düzgünlük testi:* 3×3 (3, 2) için 36 yerleşim, 36.000 örnek → her yerleşim 948–1.052 kez
  (beklenen 1.000); ki-kare 29,1 < 49,8 (35 sd, %5). Düzgün dağılım reddedilmez.
- *Olasılık hatası:* gerçek oyunlardan 229 konumda, N = 1.000 örnekle ortalama en büyük hata 0,025,
  ortalama mutlak hata 0,008; hata 1/√N hızında düşer (N = 10.000'de 0,008).
- *Testler:* 8 rastgele 6×6 gözleminde 20.000 örnekle en büyük hata < 0,025; küçük örneklerde her
  yerleşimin eşit sıklıkta üretildiği istatistiksel olarak sınanır.

**Hız:** 10×10'da 1.000 örnekten olasılık haritası boş tahtada ~6 ms, oyun sırasındaki Monte Carlo
turlarında medyan ~4 ms sürer (turların %90'ı 6 ms'nin, 3 ve daha çok aktif isabetle 11 ms'nin
altında; en uzunu 45 ms, çok kapsamalı bir durum). Kapsamaların sayımında her isabeti kaplayabilen
(gemi, konum) seçenekleri önceden çıkarılır ve dallanmada yalnızca bunlar taranır; bu, çıktıyı
değiştirmeden en çok kapsamalı gerçek durumlarda sayımı ~3 kat hızlandırdı.

```python
from amiral_batti.sampling import ConsistentLayoutSampler, monte_carlo_map

ornekleyici = ConsistentLayoutSampler(BattleshipCSP.from_observation(gozlem), seed=1)
harita = ornekleyici.probability_map(1000)          # ProbabilityMap (tahmin)
print(ornekleyici.stats.acceptance_rate)            # kabul oranı
```

## 7. Tam sayım ile örnekleme arasındaki farklar ve süre grafiği (11. hafta)

> Sorumlu: **Emir Mutlu** · Betikler: `experiments/compare_exact_vs_sampling.py`,
> `experiments/solver_timing.py` · Grafikler: `results/figures/ornekleme_vs_tam.png`,
> `results/figures/cozucu_sure.png`

![Çözücü süresi](../results/figures/cozucu_sure.png)

- **Süre:** Tam sayımın süresi tahta büyüdükçe üstel artar (log eksende düz çizgi): (3, 2, 2)
  filosuyla 4×4'te 1 ms, 10×10'da 0,32 sn; (4, 3, 3, 2) filosuyla 5×5'te 7 ms, 9×9'da 4,8 sn.
  Monte Carlo (N = 1.000) ise bütün boyutlarda 2–10 ms'de kalır.
- **Doğruluk:** Monte Carlo tahmini yansızdır; hatası yalnızca örnek sayısına bağlıdır (≈ 0,5/√N).
  Kararlar: N = 1.000'de Monte Carlo'nun seçtiği hücre %80 oranında tam sayımın en iyi hücresiyle
  aynıdır; farklı olduğunda olasılıkları birbirine çok yakın hücreler arasında seçim yapmıştır:
  seçilen hücrenin gerçek olasılığı en iyiden ortalama yalnızca **0,002** düşüktür (N = 30'da bile
  0,019). Bu yüzden atış sayısı örnek sayısından neredeyse etkilenmez (`docs/04` §6).

![Örnekleme ve tam sayım](../results/figures/ornekleme_vs_tam.png)

- **Sonuç: karma strateji.** Ajan alanların çarpımı 400.000'i aşmıyorsa tam sayım (kesin, 6×6'da
  her tur), aşıyorsa Monte Carlo kullanır. 8×8 ve 10×10'da oyun ilerleyip yerleşim sayısı düşünce
  kendiliğinden tam sayıma geçer (kullanım oranları: `results/main_method_usage.md`).
