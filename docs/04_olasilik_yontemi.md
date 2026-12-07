# Hücre olasılıkları: yöntem, tasarım ve elle hesaplanan örnekler

> Sorumlu: **Furkan Aydın** — 6. hafta: DataGenetics ve Monte Carlo incelemesi, ajanın çalışma
> notu · 7. hafta: olasılık hesabının tasarımı ve elle hesaplanan test örnekleri ·
> 8. hafta: geçerli yerleşimlerden olasılık hesaplayan fonksiyon ve testleri · 9. hafta: olasılıksal
> ajan ve 6×6 ilk deneyi (§5) · 10. hafta: 8×8/10×10 için Monte Carlo'nun ajana eklenmesi, Emir ile
> (§5) · 11. hafta: örnek sayısının atış sayısına ve karar süresine etkisi (§6) ·
> **Emir Mutlu** — 12. hafta öncesi: ana deneyden sonraki iyileştirmeler ve denemeler (§7)
>
> Kod: `amiral_batti/probability.py`, `amiral_batti/agents/probabilistic.py` ·
> Testler: `tests/test_probability.py`, `tests/test_probabilistic.py`

---

## 1. İnceleme notları (6. hafta)

### 1.1 DataGenetics olasılık yoğunluğu yöntemi (Berry, 2011)

Her turun başında:

1. Henüz batmamış **her gemi için ayrı ayrı**, tahtadaki bütün yatay ve dikey konumları dene.
2. Konum ıskalanan ya da batmış hücrelerden geçmiyorsa, kapladığı her hücrenin sayacını 1 artır.
3. Hedef modunda (aktif isabet varken) isabetten geçen konumlara büyük bir ağırlık ver.
4. Sayacı en yüksek, henüz ateş edilmemiş hücreye ateş et.

Sonuç: 10×10'da medyan **42** atış (rastgele 97, dama desenli hunt-target 64), en kötü oyun 73.

**Zayıf yanı:** gemiler bağımsız sayıldığından iki geminin aynı hücreye düştüğü imkânsız durumlar
da sayılır; isabet bilgisi kesin kısıt yerine sezgisel ağırlıkla kullanılır.

### 1.2 Monte Carlo örnekleme

Bir olasılığı tam saymak yerine rastgele örneklerle **tahmin** etmektir. Gözlemlerle tutarlı
yerleşimlerden `N` tanesi düzgün dağılımla seçilirse:

```
P̂(h) = (h hücresinde gemi bulunan örnek sayısı) / N
```

Bu tahmin yansızdır ve standart hatası `√(p(1−p)/N)`'dir. En kötü durumda (`p = 0,5`):

| Örnek sayısı N | Standart hata | %95 hata payı |
|---:|---:|---:|
| 100 | 0,050 | ±0,098 |
| 1.000 | 0,016 | ±0,031 |
| 10.000 | 0,005 | ±0,010 |

Yani örnek sayısı 100 kat artınca hata 10 kat azalır; karar süresi ise yaklaşık 100 kat artar.
Bu, projedeki **doğruluk–hız ödünleşimi** deneyinin temelidir. Önemli nokta: örneklerin gerçekten
**düzgün** seçilmesi gerekir (bkz. `03_csp_modeli.md` §5).

### 1.3 Olasılıksal ajanın çalışma mantığı (kısa not)

```
her turda:
    gözlem  <- ıskalamalar, isabetler, batan gemiler
    CSP     <- BattleshipCSP.from_observation(gözlem)               (Emir)
    S       <- CSP'nin bütün çözümleri  (6x6: tam;  10x10: Monte Carlo örnekleri)
    P       <- cell_probabilities(S)                                 (Furkan)
    hedef   <- ateş edilmemiş hücreler arasında P'si en yüksek olan
    ateş et, sonucu gözleme ekle
```

Ajan böylece hunt ve target modlarını ayrı ayrı programlamaya gerek kalmadan, tek bir kuralla
davranır: isabet yokken olasılık tahtanın ortasında yoğunlaşır (hunt), isabet olunca isabetin
komşuları öne çıkar (target).

---

## 2. Olasılık hesabının tasarımı (7. hafta)

### 2.1 Tanım

`S`: gözlemlerle tutarlı bütün filo yerleşimleri (CSP çözümleri). Her yerleşim eşit olasılıklı
kabul edilir. Bir `h` hücresinin **gemi içerme olasılığı**:

```
           |{ s ∈ S : h hücresi s'deki bir geminin hücresi }|
  P(h) =  ---------------------------------------------------
                                |S|
```

**Neden doğru?** Bayes açısından: önsel dağılım bütün geçerli yerleşimler üzerinde düzgündür
(tahta üretimimiz de böyledir, `generator.py`). Ortam deterministik olduğundan bir yerleşimin
gözlemleri üretme olasılığı ya 1 (tutarlı) ya 0'dır. Dolayısıyla sonsal dağılım `S` üzerinde
düzgündür ve `P(h)` bu sonsal dağılımdan hesaplanan **kesin marjinal olasılıktır**.

### 2.2 Özellikler (testlerle doğrulanır)

1. Iskalanan ve batan gemi hücrelerinde `P = 0`; aktif isabetlerde `P = 1`.
2. **Toplam:** bütün hücrelerin olasılıkları toplamı = batmamış gemilerin toplam uzunluğu
   (beklenen değerin doğrusallığı). 6×6 boş tahtada toplam 7'dir.
3. Gerçek bir gemi hücresinin olasılığı hiçbir zaman 0 olamaz.
4. Boş tahtada olasılık haritası tahtanın simetrilerini taşır; merkez kenardan olasıdır.

### 2.3 Karar kuralı

Ajan, **ateş edilmemiş** hücreler arasında `P(h)`'si en yüksek olanı seçer
(`most_likely_cell`). Eşitlikte ilk hücre ya da (rastgele üreteç verilirse) rastgele biri seçilir.
Not: bu açgözlü (bir adım ileriye bakan) bir kuraldır; isabet olasılığını en büyükler ama toplam
atış sayısını en küçüklemeyi garanti etmez. Bilgi kazancına dayalı bir kural ek deney olabilir.

### 2.4 Hesaplama

Çözümler bir üreteçten tek tek gelir; her çözümde her gemi hücresinin sayacı 1 artırılır.
Bellekte yalnızca `n × n` tamsayı sayaç tutulur. Sayaçlar tam sayı olduğundan olasılık kesin
kesir olarak da alınabilir (`ProbabilityMap.fraction`), elle hesaplanan örneklerle **birebir**
karşılaştırma bu sayede yapılır.

---

## 3. Elle hesaplanan test örnekleri (7. hafta)

Hücre adları: sütun harfi + satır numarası (A1 sol üst). Her örnek `tests/test_probability.py`
içinde aynı adla bir testtir.

### Örnek 1 — 3×3, tek 2'lik gemi, atış yok

Konumlar: 3 satır × 2 yatay + 3 sütun × 2 dikey = **12**. Bir hücreyi kaplayan konum sayısı:
köşe 2, kenar ortası 3, merkez 4.

```
        A      B      C
  1   2/12   3/12   2/12        köşe   = 1/6
  2   3/12   4/12   3/12        kenar  = 1/4
  3   2/12   3/12   2/12        merkez = 1/3
```

Kontrol: toplam = (4·2 + 4·3 + 4) / 12 = 24/12 = 2 = gemi uzunluğu. ✔

### Örnek 2 — Örnek 1 + B2 (merkez) ıskalama

Merkezden geçen 4 konum elenir, **8** konum kalır. Merkez dışındaki her hücre tam 2 konumda
bulunur → her biri **2/8 = 1/4**, merkez 0. Toplam 8 · 1/4 = 2. ✔

### Örnek 3 — Öneri örneğinin küçük hâli (4×4, tek 2'lik gemi)

B2 isabet, A2 (solu) ve B1 (üstü) ıskalama. B2'yi kaplayan 4 konum: A2-B2 (A2 ıskalama ✗),
B1-B2 (B1 ıskalama ✗), **B2-C2** ✔, **B2-B3** ✔. Yerleşim sayısı **2** →
`P(C2) = P(B3) = 1/2`, `P(B2) = 1`.

### Örnek 4 — 3×3, gemiler 3 ve 2, atış yok

3'lük gemi bir satırı ya da sütunu tamamen kaplar (6 konum). 2'lik gemi için kalan seçenek:
3'lük gemi kenar satır/sütundaysa 7, ortadaysa 4. Toplam = 4·7 + 2·4 = **36**.

- **B2 (merkez):** 3'lük gemi orta satır/sütunda → 4 + 4 = 8; 3'lük gemi kenardayken (4 durum)
  2'lik geminin 7 seçeneğinden 3'ü merkezden geçer → 12. Toplam **20**.
- **A1 (köşe):** 3'lük gemi 1. satır ya da A sütununda → 7 + 7 = 14; orta satırda 1, orta sütunda 1,
  3. satırda 2, C sütununda 2 → toplam **20**.
- Her yerleşim 5 hücre kapladığından toplam kaplama 36 · 5 = 180 = 9 · 20 → **her hücre 20/36 = 5/9**.

### Örnek 5 — İki isabet farklı gemilere ait (K6 kısıtı)

3×3, iki 2'lik gemi; A1 ve B1 isabet, hiçbiri batmadı. A1-B1 tek gemi olamaz (batmış olurdu).
A1'in gemisi A1-B1 olamayacağına göre **A1-A2**'dir. B1'in gemisi **B1-C1** ya da **B1-B2**'dir.
Yerleşim sayısı **2** → `P(A2) = 1`, `P(C1) = P(B2) = 1/2`, `P(C2) = 0`.

### Örnek 6 — Batan gemi bilgisi

3×3, gemiler 3 ve 2; 2'lik gemi **A1-B1** battı, A2 isabet. Kalan 3'lük gemi A2'yi kaplamalı;
dikey A1-A3 batık A1'den geçtiği için olamaz → tek yerleşim **A2-C2**: `P(B2) = P(C2) = 1`.

### Örnek 7 — Öneri metnindeki örnek (6×6, gemiler 3-2-2)

D4 isabet, C4 ve D3 ıskalama → **4.266** yerleşim. Durum köşegene göre simetrik olduğundan
`P(E4) = P(D5) = 1226/2133 ≈ 0,575`. F4 de ıskalama olursa **2.869** yerleşim kalır ve
`P(D5) ≈ 0,696 > P(E4) ≈ 0,451` (ayrıntı: `03_csp_modeli.md`).

---

## 4. Uygulama (8. hafta)

```python
from amiral_batti.csp import BattleshipCSP, BacktrackingSolver
from amiral_batti.probability import cell_probabilities, probability_map, most_likely_cell

cozumler = BacktrackingSolver(BattleshipCSP.from_observation(gozlem)).solutions()
harita = cell_probabilities(cozumler, gozlem.size)     # ProbabilityMap
harita.probability((3, 4))      # 0.575...
harita.fraction((3, 4))         # Fraction(1226, 2133)
harita.total                    # tutarlı yerleşim sayısı
print(harita.to_text(gozlem))   # terminalde ızgara

# Kısayol: gözlemden doğrudan harita ve en olası hücre
harita = probability_map(gozlem)
hedef = most_likely_cell(harita, gozlem)
```

**Testler (`tests/test_probability.py`):** yukarıdaki 7 örnek kesin kesirlerle; 15 rastgele
gözlemde olasılık toplamı = kalan gemi uzunluğu, ıskalama/batık = 0, aktif isabet = 1, gerçek gemi
hücresi > 0; boş tahtada simetri; tutarsız gözlemde anlamlı hata.

**Görsel:** `results/figures/olasilik_haritalari_6x6.png` (boş tahta, öneri örneği ve F4'lü varyant).

**Performans:** 6×6 boş tahtada 56.824 yerleşimden harita ~0,2 sn; oyun ilerledikçe yerleşim
sayısı hızla düşer (ör. 10 atış sonra birkaç yüz) ve hesap milisaniyelere iner.

## 5. Olasılıksal ajan (9.–10. hafta)

Kod: `amiral_batti/agents/probabilistic.py` (`ProbabilisticAgent`, kayıtlı adı `probabilistic`) ·
Testler: `tests/test_probabilistic.py` · Deney: `experiments/run_probabilistic.py`

§1.3'teki notun doğrudan uygulamasıdır. Her turda:

1. `BattleshipCSP.from_observation(gozlem)` ile CSP kurulur.
2. Geri izlemeli çözücü bütün tutarlı yerleşimleri üretir, `cell_probabilities` ile aynı biçimde
   sayılır (çözümler bellekte tutulmaz).
3. Ateş edilmemiş hücreler arasında P'si en yüksek olana ateş edilir. Eşitlikte ajanın tohumlu
   rastgele sayı üreteciyle seçilir; aynı tahta + aynı tohum her zaman aynı oyunu verir.

Hunt ve target modları ayrıca yazılmamıştır. İsabet yokken olasılık tahtanın ortasında yoğunlaşır
(boş 6×6'da en olası hücreler ortadaki dört hücredir). İsabet gelince K5 kısıtı yüzünden isabetin
komşuları öne çıkar. Gemi battığında K4 o hücreleri kapatır; batan geminin çevresine boşuna ateş edilmez.

**Önbellek.** Boş tahta haritası her oyunda aynıdır. Tahta ve filo başına bir kez hesaplanır
(6×6'da 56.824 yerleşimin tam sayımı; 8×8 ve 10×10'da 50.000 Monte Carlo örneği). Oyundan bağımsız
sabit bir tohumla hesaplandığı için sonuçlar çalıştırma sırasından ve paralel işçi sayısından
bağımsızdır.

**8×8 ve 10×10: Monte Carlo örnekleme (10. hafta, Emir ile).** 8×8 (≈ 20 milyon) ve 10×10
(≈ 15 milyar) tahtalarda oyunun başında tam sayım yapılamaz. Ajan her turda şu sırayı izler:

| Adım | Koşul | Yöntem |
|---|---|---|
| 1 | Alanların çarpımı ≤ `max_search_space` (400.000) | **Tam sayım** (`max_solutions` = 200.000 aşılırsa kesilir) |
| 2 | Aksi hâlde | **Monte Carlo**: `n_samples` (1.000) düzgün tutarlı yerleşim örneği (`docs/03` §6) |
| 3 | Örnekleyici deneme bütçesinde yeterli örnek bulamazsa | Son çare: bağımsız gemi yoğunluğu (DataGenetics tarzı) |

6×6'da alanların çarpımı en fazla 172.800 olduğundan her tur tam sayımdır; 6×6 sonuçları bu
değişiklikten etkilenmedi (aynı 1.000 oyun birebir aynı). 8×8 ve 10×10'da oyun ilerleyip yerleşim
sayısı düşünce ajan kendiliğinden tam sayıma geçer. Hangi turda hangi yöntemin kullanıldığı
`method_counts` ve `mode` ile izlenir ve demoda gösterilir; oranlar `results/main_method_usage.md`
dosyasındadır. Monte Carlo eklenince büyük tahtada karar süresi de düştü: önceki geçici yöntemle
atış başına 80–170 ms iken artık ~25 ms (tek süreç).

**Sonuç (6×6, aynı 1.000 tahta, `results/probabilistic_6x6_summary.md`):**

| Ajan | Ortalama atış | Medyan | %90 | Maks | ms/atış |
|---|---:|---:|---:|---:|---:|
| Rastgele | 32,26 | 33 | 36 | 36 | 0,0002 |
| Hunt-target + dama + batan gemi (en güçlü baseline) | 20,22 | 21 | 25 | 29 | 0,0002 |
| **Olasılıksal ajan** | **18,03** | **18** | **23** | **27** | 8,9 |

Olasılıksal ajan en güçlü baseline'dan ortalamada **2,19 atış (%10,8)** daha az atış yapar.
Aynı tahtada oyunların %63,6'sında daha iyi, %6,6'sında eşit, %29,8'inde daha kötüdür. Bunun
bedeli karar süresidir: atış başına ~9 ms (baseline'lar ~0,0002 ms). Grafik:
`results/figures/olasiliksal_6x6.png`.

Büyük tahtalardaki sonuçlar (Monte Carlo ile, 1.000'er oyun) ana deneydedir:
`docs/08_ana_deney_sonuclari.md`.

## 6. Örnek sayısının etkisi ve seçimi (11. hafta)

> Sorumlu: **Furkan Aydın** · Betik: `experiments/sample_size_study.py` ·
> Sonuç: `results/sample_size_summary.md` · Grafik: `results/figures/ornek_sayisi.png`

8×8 ve 10×10'da aynı 300 tahtada N ∈ {25, 50, 100, 250, 500, 1.000, 2.000} ile oynatıldı.

![Örnek sayısı](../results/figures/ornek_sayisi.png)

| N | 8×8 ortalama atış | 10×10 ortalama atış | Std. hata (0,5/√N) |
|---:|---:|---:|---:|
| 25 | 29,64 ± 0,64 | 45,03 ± 1,08 | 0,100 |
| 50 | 30,21 ± 0,69 | 44,76 ± 1,03 | 0,071 |
| 100 | 29,91 ± 0,66 | 44,14 ± 1,03 | 0,050 |
| 250 | 29,25 ± 0,68 | 45,16 ± 1,04 | 0,032 |
| 500 | 29,50 ± 0,67 | 44,22 ± 0,99 | 0,022 |
| 1.000 | 29,02 ± 0,65 | 44,50 ± 1,04 | 0,016 |
| 2.000 | 29,19 ± 0,65 | 44,58 ± 1,00 | 0,011 |

**Bulgular.**

1. **Atış sayısı örnek sayısından neredeyse etkilenmiyor.** Aynı tahtalarda N = 2.000 ile
   karşılaştırıldığında farklar −0,44 ile +1,02 atış arasında. 12 karşılaştırmada yalnızca 8×8'de
   N = 50 sınırda anlamlı (+1,02 ± 0,76); N = 25'te bile fark anlamlı değil, yani N küçüldükçe
   düzenli bir kötüleşme yok (12 karşılaştırmada birinin şansla anlamlı çıkması beklenir).
2. Nedenleri: boş tahtanın haritası her zaman 50.000 örnekle hesaplanır; bir isabetten sonra
   örnekler isabetin çevresinde toplanır ve en olası komşu az örnekle de doğru seçilir; oyunun
   sonunda ajan tam sayıma geçer ve bu kısım N'den bağımsızdır. Ayrıca Monte Carlo farklı bir hücre
   seçtiğinde bile bu hücrenin gerçek olasılığı en iyiden ortalama yalnızca 0,002 (N = 1.000) ile
   0,019 (N = 30) düşüktür (`results/sampling_vs_exact.md`, Emir).
3. Karar süresi N ile yalnızca yavaş artar; sürenin büyük kısmı oyun sonundaki tam sayımdan gelir.

**Seçim: N = 1.000.** Kural: en büyük N ile aynı tahtalarda anlamlı biçimde kötü olmayan ve olasılık
tahmininin en kötü durum standart hatası 0,5/√N ≤ 0,016 olan en küçük N. Yalnızca atış sayısına
bakılsaydı N = 25 de yeterdi; ama ısı haritası ve oracle ile karşılaştırma olasılıkların kendisini
kullandığı için doğruluğu da hedefledik. 10×10'da 1.000 örnekli bir harita yalnızca ~4–6 ms sürer
(boş tahtada ~6 ms, oyun sırasındaki Monte Carlo turlarında medyan ~4 ms; makine boşken, tek süreç).

## 7. Ana deneyden sonraki iyileştirmeler ve denenen fikirler (12. hafta öncesi)

> Sorumlu: **Emir Mutlu** · Betikler: `experiments/compare_samplers.py`,
> `experiments/datagenetics_comparison.py`, `experiments/search_rule_trials.py` · Sonuçlar:
> `results/sampler_comparison.md`, `results/datagenetics_comparison.md`, `results/search_rule_trials.md`

Ana deneyden sonra ajanın zayıf noktaları üzerinde çalışıldı. Her değişiklik önce ölçüldü. Atış
sayısını değiştirebilecek bir değişiklik yalnızca, açgözlü kurala göre farkın %95 güven aralığı
sıfırı dışlarsa benimsenecekti. Bu ölçüm, ana deneyden ayrı 2.000 tahtada (10×10, tahta 1000–2999)
eşleştirilmiş olarak yapıldı.

**1. Monte Carlo örnekleyicisi (benimsendi).** Aktif isabet varken ilk sürümün kabul oranı isabet
sayısıyla çöküyordu; bazı turlarda istenen 1.000 örneğe ulaşılamıyor ya da son çare yöntemine
düşülüyordu. Yeni "isabet kapsamalı" örnekleyici de tam düzgündür ama kabul oranı isabet sayısıyla
düşmez (`docs/03` §6). Ana deneyin ilk 100 oyunundaki aynı gözlemlerde (10×10, aktif isabetli 962
Monte Carlo turu) kabul oranı 1 isabetle %36 → %58, 5 ve daha çok isabetle %0,6 → %72 oldu; istenen
1.000 örneğe ulaşılamayan tur sayısı 22'den 0'a indi, 5 ve daha çok isabetli turlarda bir harita
ortalama 207 ms yerine 9 ms sürdü (`results/sampler_comparison.md`). İki yöntem de tam düzgün
olduğundan bu bir doğruluk değil, güvenilirlik ve hız iyileştirmesidir; atış sayısı da rastlantı
sınırları içinde kaldı (ana deney yeniden çalıştırıldı, `docs/08`).

**2. DataGenetics yöntemiyle aynı ortamda karşılaştırma.** Ana deneyde ajanımızın 10×10 medyanı (44)
DataGenetics'in olasılık yoğunluğu yöntemi için bildirdiği 42'den yüksekti. Makalenin yöntemi ajan
olarak eklendi (`datagenetics`, `amiral_batti/agents/density.py`): her gemi için gözlemlerle çelişmeyen
konumlar **ayrı ayrı** sayılır, isabetten geçen konumlara büyük ağırlık verilir. İki ajan her ayarda
aynı 3.000 tahtada oynatıldı (fark = DataGenetics − olasılıksal ajan; kalın: anlamlı):

| Tahta | Olasılıksal ajan: ortalama (medyan) | DataGenetics: ortalama (medyan) | Fark ± %95 GA |
|---|---:|---:|---:|
| 6×6 | 18,02 (18) | 17,98 (18) | −0,03 ± 0,15 |
| 8×8 | 29,24 (29) | 29,55 (29) | **+0,32 ± 0,26** |
| 10×10 | 44,92 (44) | 44,87 (44) | −0,05 ± 0,40 |
| 10×10, sıralı yerleştirme | 44,45 (44) | 44,81 (44) | +0,36 ± 0,41 |

- **Atış sayısında iki yöntem neredeyse aynı;** yalnızca 8×8'de ajanımız anlamlı biçimde iyi (0,3
  atış, ~%1).
- **Makaledeki 42 bizim ortamımızda yöntemin kendisiyle de çıkmıyor** (medyan 44). Yani aradaki fark
  ajanımızın yönteminden değil, ortamın ayrıntılarından (tahta üretimi, kurallar, ölçüm) gelir; makale
  bunları ayrıntılı vermez. Gemileri sırayla yerleştiren, düzgün olmayan üretim de farkı açıklamıyor.
- **Neden bu kadar yakın?** Tam sayımın yapılabildiği turlarda (ajanımızın oyunlarından her tahtada
  ~660–790 tur) ayrı sayımın seçtiği hücre %78–81 olasılıkla gerçekten en olası hücredir; değilse bile
  gerçek olasılığı en iyiden ortalama yalnızca 0,010–0,022 düşüktür. Bu, 1.000 örnekli Monte Carlo'nun
  düzeyine yakındır (6×6'da aynı karar %80, olasılık kaybı 0,002; `results/sampling_vs_exact.md`). Ayrı
  sayım gemilerin birbirini dışlamasını hesaba katmadığı için olasılıkları doğru ölçeklemez, ama
  hücrelerin sırasını büyük ölçüde korur; açgözlü kural da yalnızca en yüksek hücreye baktığından fark
  atış sayısına yansımaz.
- **Sonuç:** ajanımızın farkı atış sayısında değil, olasılıkların doğruluğundadır (ısı haritası ve
  olasılıkların kendisini kullanan her hesap için). Ayrı sayım ise atış başına 30–90 kat hızlıdır.

**3. Küçük gemi ağırlıklı arama (benimsenmedi).** Zor tahtalarda zaman en çok son kalan 2'lik gemiyi
ararken kaybediliyordu (`docs/08` §5). Aktif isabet yokken hücre puanı `Σ_L P_L(h) · L^(−α)` yapıldı;
`P_L(h)`, `h`'nin `L` uzunluğundaki bir gemiye ait olma olasılığıdır. Böylece küçük gemilere ait
olabilecek hücreler öne çıkar (α = 0 açgözlü kuralın kendisidir). Denenen üç α değerinin üçü de
açgözlü kuraldan biraz daha az atış yaptı (0,18–0,43 atış), ama hiçbiri anlamlı değil (aşağıdaki
tablo). Küçük kazanç arama ıskalamalarından geliyor (α = 1'de 23,00 → 22,51); etkisi varsa yarım
atıştan küçüktür.

**4. İki adım ileri bakış (benimsenmedi).** Açgözlü kural yalnızca bir sonraki atışın isabet
olasılığına bakar. En olası 6 aday hücre arasından, sonraki iki atışta beklenen isabet sayısı en
yüksek olan seçildi:

    P(h) + P(h) · max P(h' | h isabet) + (1 − P(h)) · max P(h' | h ıskalama)

Koşullu olasılıklar her turda ayrıca çekilen 2.000 düzgün örnekten tahmin edildi. Her turda
kullanıldığında ajan **anlamlı biçimde kötüleşti** (+3,10 ± 0,57 atış): arama ıskalaması azaldı
(23,00 → 21,65) ama hedef ıskalaması neredeyse iki katına çıktı (4,87 → 9,32). Olası nedeni koşullu
olasılıkların örnek gürültüsüdür: az örneğe dayanan dallarda (ör. olasılığı düşük bir hücrenin isabet
dalı) en büyük değer abartılır ve kural, isabetin en olası komşusu yerine başka bir hücreye yönelir.
Yalnızca aramada kullanıldığında fark yok (−0,11 ± 0,50).

Sonuçlar (10×10, ana deneyden ayrı 2.000 tahta, `results/search_rule_trials.md`; fark = kural −
açgözlü kural, kalın: anlamlı):

| Kural | Ortalama atış (medyan) | Arama ıskalaması | Hedef ıskalaması | Fark ± %95 GA |
|---|---:|---:|---:|---:|
| Açgözlü (ana yöntem) | 44,88 (44) | 23,00 | 4,87 | – |
| Küçük gemi ağırlıklı, α = 0,5 | 44,61 (44) | 22,69 | 4,91 | −0,27 ± 0,48 |
| Küçük gemi ağırlıklı, α = 1 | 44,45 (44) | 22,51 | 4,94 | −0,43 ± 0,51 |
| Küçük gemi ağırlıklı, α = 2 | 44,69 (44) | 22,79 | 4,90 | −0,18 ± 0,52 |
| İki adım ileri bakış (her tur) | 47,98 (47) | 21,65 | 9,32 | **+3,10 ± 0,57** |
| İki adım ileri bakış (yalnızca arama) | 44,77 (44) | 22,88 | 4,89 | −0,11 ± 0,50 |

**Sonuç:** hiçbir aday benimseme ölçütünü geçmedi; ajan açgözlü kuralla kaldı. Zor tahtalardaki son
gemi sorunu (`docs/08` §5) hücre puanının bu basit değişiklikleriyle belirgin biçimde azalmıyor.
