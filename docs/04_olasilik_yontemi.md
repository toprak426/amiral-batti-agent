# Hücre olasılıkları: yöntem, tasarım ve elle hesaplanan örnekler

> Sorumlu: **Furkan Aydın** — 6. hafta: DataGenetics ve Monte Carlo incelemesi, ajanın çalışma
> notu · 7. hafta: olasılık hesabının tasarımı ve elle hesaplanan test örnekleri ·
> 8. hafta: geçerli yerleşimlerden olasılık hesaplayan fonksiyon ve testleri · 9. hafta: olasılıksal
> ajan ve 6×6 ilk deneyi (§5) · 10. hafta: 8×8/10×10 için Monte Carlo'nun ajana eklenmesi, Emir ile
> (§5) · 11. hafta: örnek sayısının atış sayısına ve karar süresine etkisi (§6)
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
| 25 | 29,34 ± 0,66 | 44,48 ± 1,06 | 0,100 |
| 100 | 29,89 ± 0,66 | 45,01 ± 1,06 | 0,050 |
| 250 | 29,26 ± 0,68 | 44,81 ± 1,08 | 0,032 |
| 1.000 | 29,21 ± 0,68 | 44,82 ± 1,07 | 0,016 |
| 2.000 | 28,93 ± 0,66 | 45,21 ± 1,14 | 0,011 |

**Bulgular.**

1. **Atış sayısı örnek sayısından neredeyse etkilenmiyor.** Aynı tahtalarda N = 2.000 ile
   karşılaştırıldığında farkların hepsi bir atıştan küçük ve güven aralıklarının içinde (12
   karşılaştırmada yalnızca 8×8'de N = 100 sınırda anlamlı; daha küçük N'lerde fark yok, yani
   düzenli bir kötüleşme yok).
2. Nedenleri: boş tahtanın haritası her zaman 50.000 örnekle hesaplanır; bir isabetten sonra
   örnekler isabetin çevresinde toplanır ve en olası komşu az örnekle de doğru seçilir; oyunun
   sonunda ajan tam sayıma geçer ve bu kısım N'den bağımsızdır. Ayrıca Monte Carlo farklı bir hücre
   seçtiğinde bile bu hücrenin gerçek olasılığı en iyiden ortalama yalnızca 0,002 (N = 1.000) ile
   0,017 (N = 30) düşüktür (`results/sampling_vs_exact.md`, Emir).
3. Karar süresi N ile yalnızca yavaş artar; sürenin büyük kısmı oyun sonundaki tam sayımdan gelir.

**Seçim: N = 1.000.** Kural: en büyük N ile aynı tahtalarda anlamlı biçimde kötü olmayan ve olasılık
tahmininin en kötü durum standart hatası 0,5/√N ≤ 0,016 olan en küçük N. Yalnızca atış sayısına
bakılsaydı N = 25 de yeterdi; ama ısı haritası ve oracle ile karşılaştırma olasılıkların kendisini
kullandığı için doğruluğu da hedefledik. N = 1.000 örnek bir kararı yalnızca ~3–16 ms uzatır
(10×10'da boş tahtada ~6 ms, isabetli durumda ~16 ms).
