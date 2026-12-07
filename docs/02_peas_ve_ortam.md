# PEAS tanımı ve ortam özellikleri

> Sorumlu: **Bertuğ Has** (6. hafta)

## PEAS

| | Amiral Battı gemi bulma ajanı |
|---|---|
| **P — Performans ölçütü** | Bütün gemileri batırmak için gereken **atış sayısı** (az olan iyi; ana ölçüt). İkincil: atış başına karar süresi (ms), ikili karşılaştırmada kazanma oranı, oracle'a uzaklık. |
| **E — Ortam** | `n × n` gizli rakip tahtası (6×6, 8×8, 10×10) ve üzerine kurallara uygun yerleştirilmiş filo (3-2-2 / 4-3-3-2 / 5-4-3-3-2). Gemiler yatay ya da dikeydir, değebilir, çakışamaz. |
| **A — Eyleyiciler** | Her turda henüz ateş edilmemiş **tek bir hücreye ateş etmek** (ör. `E4`). |
| **S — Algılayıcılar** | Atışın sonucu: **ıskalama / isabet / battı**; gemi battığında batan geminin uzunluğu ve hücreleri. Ajan ayrıca tahta boyutunu ve filonun gemi uzunluklarını bilir. |

Kodda karşılıkları: ortam `amiral_batti/board.py` (`Board.fire`), algılayıcı girdisi
`amiral_batti/observation.py` (`Observation`), eylem `Agent.select_shot` dönüş değeri.

## Ortam özellikleri

| Özellik | Bu proje | Gerekçe |
|---|---|---|
| Gözlemlenebilirlik | **Kısmen gözlemlenebilir** | Gemilerin yeri gizlidir; ajan yalnızca ateş ettiği hücrelerin sonucunu görür. |
| Deterministik / stokastik | **Deterministik** | Aynı tahtada aynı hücreye ateş etmek her zaman aynı sonucu verir; ortamın bir sonraki durumu, şimdiki durum ve eylemle tamamen belirlenir. Ajanın yaşadığı belirsizlik, sonucun rastgele olmasından değil **gemilerin yerini bilmemesinden** (kısmi gözlem) kaynaklanır. |
| Epizodik / ardışık | **Ardışık** | Her atış sonraki kararları etkiler: bir ıskalama olası yerleşimleri eler, bir isabet komşuları değerli kılar. |
| Statik / dinamik | **Statik** | Ajan düşünürken tahta değişmez; rakip gemileri hareket ettirmez. (Karar süresini ölçüyoruz ama süre ortamı değiştirmez.) |
| Ayrık / sürekli | **Ayrık** | Sonlu sayıda hücre, sonlu eylem, ayrık turlar ve üç olası algı. |
| Tek / çok ajanlı | **Tek ajanlı** | Rakip gemilerini oyun başında yerleştirmiştir ve sonra hiçbir şey yapmaz; bu yüzden ortamın bir parçası olarak modellenir. (Kazanma oranı iki ajanın ayrı tahtalardaki tek ajanlı oyunlarından hesaplanır.) |
| Bilinen / bilinmeyen | **Bilinen** | Oyun kuralları ve filo ajan tarafından bilinir. |

## Durum, eylem ve inanç durumu

- **Gerçek durum:** gizli filo yerleşimi + o ana kadar yapılan atışlar.
- **Eylem kümesi:** ateş edilmemiş hücreler (başta `n²`, her turda bir azalır). Aynı hücreye ikinci
  atış ve tahta dışına atış ortam tarafından reddedilir.
- **Hedef:** filodaki bütün gemi hücrelerinin isabet alması (10×10'da 17 isabet).
- **İnanç durumu (belief state, AIMA 4.4):** gözlemlerle çelişmeyen bütün filo yerleşimlerinin
  kümesi `S`. Olasılıksal ajan `S`'yi CSP ile hesaplar ve her hücre için `P(gemi)` çıkarır.
  6×6 boş tahtada `|S| = 56.824`, 10×10 boş tahtada `|S| ≈ 15 milyar`.

## Ajan türleri (AIMA Bölüm 2 sınıflandırması)

| Ajan | Tür | Neden |
|---|---|---|
| Rastgele | Basit (durumsuz) ajan | Yalnızca hangi hücrelerin boş olduğuna bakar. |
| Hunt-target | Model tabanlı refleks ajanı | İç durum (hedef yığını) tutar; "isabet varsa komşuya ateş et" kuralını uygular. |
| Olasılıksal ajan (`agents/probabilistic.py`) | Model tabanlı, fayda odaklı ajan | İnanç durumunu (tutarlı yerleşimler; büyük tahtada onlardan düzgün örnekler) tutar ve isabet olasılığı en yüksek eylemi seçer. |
| Oracle (`agents/oracle.py`) | Üst sınır | İlk isabette o geminin tamamı açıklanır; gemiyi yine kendisi bulmak zorundadır. Ajan arayüzünün tek istisnasıdır. |

## Varsayımlar (raporda açıkça belirtilecek)

1. Gemiler yatay ya da dikeydir; **birbirine değebilir** (klasik Milton Bradley / Hasbro kuralı), çakışamaz.
2. Gemi battığında ortam **batan geminin uzunluğunu ve hücrelerini** bildirir.
3. Rakip gemilerini **rastgele (düzgün dağılımla)** yerleştirir; ajanlar da her geçerli yerleşimi
   eşit olası kabul eder. Bilinçli / hasmane yerleştirme ek deney olarak düşünülmüştür.
4. Sonuçlar kesindir (gürültüsüz isabet/ıskalama bilgisi). Gerçek arama-kurtarma problemlerinde
   bu varsayım geçerli değildir; sonuçlar doğrudan genellenmemelidir.
