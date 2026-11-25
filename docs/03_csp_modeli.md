# Gemi yerleşimlerinin CSP olarak modellenmesi ve geri izlemeli çözücü

> Sorumlu: **Emir Mutlu** — 1. hafta: CSP incelemesi ve kısıt listesi · 2. hafta: CSP modeli ve örnek ·
> 3. hafta: 6×6'da bütün tutarlı yerleşimleri bulan geri izlemeli çözücü
>
> Kod: `amiral_batti/csp/model.py`, `amiral_batti/csp/solver.py` · Testler: `tests/test_csp.py`

---

## 1. Kısıt tatmini problemi (CSP) nedir? (1. hafta incelemesi)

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

## 2. Amiral Battı'nın kısıtları (1. hafta)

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

## 3. CSP modeli (2. hafta)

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

## 4. Geri izlemeli çözücü (3. hafta)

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
olarak doğrular. Olasılıksal ajan bu hesabı her atışta yapacağından 10×10'da Monte Carlo
örnekleme gerekir (10. hafta).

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

## 5. Sonraki adımlar

- **8. hafta (plana göre):** CSP'nin oyun içinde her atıştan sonra kurulması (tamamlandı:
  `BattleshipCSP.from_observation`).
- **10. hafta:** 10×10 için Monte Carlo. Dikkat: geri izlemeli aramayı rastgele değer sırasıyla
  çalıştırıp ilk çözümü almak **düzgün dağılımlı örnek vermez** (az çözümlü dallar fazla seçilir).
  Düzgün örnek için seçenekler: (a) önselden üretip gözlemlerle çelişenleri reddetmek (az isabet
  varken hızlı), (b) CSP ile kısıtlı üretim + önem ağırlıklandırma, (c) MCMC. 6×6'da tam sonuçla
  karşılaştırılarak seçilecek.
