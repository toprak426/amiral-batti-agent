# Örnek sayısının etkisi (Monte Carlo, olasılıksal ajan)

- Oyun sayısı: her (tahta, N) için 300, bütün N değerleri aynı tahtalarda; taban tohum 2026
- (CSV'den yeniden üretildi)
- Komut: `python experiments/sample_size_study.py`

## 8x8

| N | Ortalama atış ± %95 GA | Medyan | Fark (N − 2000), aynı tahtalar | Std. hata 0,5/√N | ms/atış |
|---:|---:|---:|---:|---:|---:|
| 25 | 29.34 ± 0.66 | 29 | +0.41 ± 0.80 | 0.100 | 64.4 |
| 50 | 29.66 ± 0.64 | 29 | +0.72 ± 0.75 | 0.071 | 61.4 |
| 100 | 29.89 ± 0.66 | 29.5 | +0.96 ± 0.80 (anlamlı) | 0.050 | 64.2 |
| 250 | 29.26 ± 0.68 | 29 | +0.32 ± 0.83 | 0.032 | 64.2 |
| 500 | 29.63 ± 0.70 | 29 | +0.69 ± 0.77 | 0.022 | 60.6 |
| 1000 | 29.21 ± 0.68 | 29 | +0.28 ± 0.74 | 0.016 | 69.3 ← seçilen |
| 2000 | 28.93 ± 0.66 | 29 | – | 0.011 | 70.3 |

## 10x10

| N | Ortalama atış ± %95 GA | Medyan | Fark (N − 2000), aynı tahtalar | Std. hata 0,5/√N | ms/atış |
|---:|---:|---:|---:|---:|---:|
| 25 | 44.48 ± 1.06 | 43 | -0.73 ± 1.37 | 0.100 | 34.8 |
| 50 | 44.64 ± 1.06 | 44 | -0.57 ± 1.35 | 0.071 | 37.5 |
| 100 | 45.01 ± 1.06 | 44.5 | -0.19 ± 1.35 | 0.050 | 33.2 |
| 250 | 44.81 ± 1.08 | 44 | -0.40 ± 1.35 | 0.032 | 36.7 |
| 500 | 44.95 ± 1.05 | 44 | -0.25 ± 1.27 | 0.022 | 41.9 |
| 1000 | 44.82 ± 1.07 | 44 | -0.39 ± 1.25 | 0.016 | 44.3 ← seçilen |
| 2000 | 45.21 ± 1.14 | 44 | – | 0.011 | 53.3 |

## Bulgular ve seçim

- **Atış sayısı örnek sayısından neredeyse etkilenmiyor.** Sınırda anlamlı çıkan: 8x8 N=100 (+0.96 ± 0.80). Ama daha küçük N'lerde fark anlamlı değil; yani N küçüldükçe düzenli bir kötüleşme yok. 12 karşılaştırmada %5 düzeyinde bir tanesinin şansla anlamlı çıkması beklenir (çoklu karşılaştırma).
- Atış sayısının N'ye bu kadar az duyarlı olmasının nedenleri: (1) boş tahtanın haritası her zaman 50.000 örnekle hesaplanır; (2) bir isabetten sonra örnekler isabetin çevresinde toplanır ve en olası komşu az örnekle de doğru seçilir; (3) oyunun sonuna doğru yerleşim sayısı azalınca ajan tam sayıma geçer, bu kısım N'den bağımsızdır.
- **Karar süresi de N ile çok az artıyor:** sürenin büyük kısmı oyun sonundaki tam sayımdan ve CSP'nin kurulmasından geliyor. (Süreler 14 paralel süreçte ölçüldüğü için tek başına çalıştırmadakinden yüksektir.)
- **Seçim kuralı:** en büyük N ile aynı tahtalarda anlamlı biçimde kötü olmayan ve olasılık tahmininin en kötü durum standart hatası 0,5/√N ≤ 0.016 olan en küçük N. 8x8: N=1000, 10x10: N=1000. Ajanın varsayılanı **N=1000** (`amiral_batti/agents/probabilistic.py`, `DEFAULT_SAMPLES`). Doğruluk ölçütü, ısı haritasının ve olasılıkların kendisinin de güvenilir olması içindir; yalnızca atış sayısına bakılsaydı N=25 de yeterdi.
