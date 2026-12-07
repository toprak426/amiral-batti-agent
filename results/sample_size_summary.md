# Örnek sayısının etkisi (Monte Carlo, olasılıksal ajan)

- Oyun sayısı: her (tahta, N) için 300, bütün N değerleri aynı tahtalarda; taban tohum 2026
- Süre: 544 sn (paralel)
- Komut: `python experiments/sample_size_study.py`

## 8x8

| N | Ortalama atış ± %95 GA | Medyan | Fark (N − 2000), aynı tahtalar | Std. hata 0,5/√N | ms/atış |
|---:|---:|---:|---:|---:|---:|
| 25 | 29.64 ± 0.64 | 29 | +0.44 ± 0.79 | 0.100 | 62.3 |
| 50 | 30.21 ± 0.69 | 30 | +1.02 ± 0.76 (anlamlı) | 0.071 | 56.5 |
| 100 | 29.91 ± 0.66 | 30 | +0.72 ± 0.82 | 0.050 | 60.9 |
| 250 | 29.25 ± 0.68 | 28 | +0.05 ± 0.80 | 0.032 | 58.2 |
| 500 | 29.50 ± 0.67 | 29 | +0.31 ± 0.74 | 0.022 | 57.5 |
| 1000 | 29.02 ± 0.65 | 29 | -0.18 ± 0.70 | 0.016 | 62.1 ← seçilen |
| 2000 | 29.19 ± 0.65 | 28 | – | 0.011 | 61.4 |

## 10x10

| N | Ortalama atış ± %95 GA | Medyan | Fark (N − 2000), aynı tahtalar | Std. hata 0,5/√N | ms/atış |
|---:|---:|---:|---:|---:|---:|
| 25 | 45.03 ± 1.08 | 44.5 | +0.45 ± 1.28 | 0.100 | 37.1 |
| 50 | 44.76 ± 1.03 | 44 | +0.18 ± 1.27 | 0.071 | 41.2 |
| 100 | 44.14 ± 1.03 | 44 | -0.44 ± 1.21 | 0.050 | 37.8 |
| 250 | 45.16 ± 1.04 | 44 | +0.58 ± 1.20 | 0.032 | 40.4 |
| 500 | 44.22 ± 0.99 | 43 | -0.35 ± 1.23 | 0.022 | 41.1 |
| 1000 | 44.50 ± 1.04 | 44 | -0.08 ± 1.22 | 0.016 | 41.6 ← seçilen |
| 2000 | 44.58 ± 1.00 | 44 | – | 0.011 | 46.8 |

## Bulgular ve seçim

- **Atış sayısı örnek sayısından neredeyse etkilenmiyor.** Sınırda anlamlı çıkan: 8x8 N=50 (+1.02 ± 0.76). Ama daha küçük N'lerde fark anlamlı değil; yani N küçüldükçe düzenli bir kötüleşme yok. 12 karşılaştırmada %5 düzeyinde bir tanesinin şansla anlamlı çıkması beklenir (çoklu karşılaştırma).
- Atış sayısının N'ye bu kadar az duyarlı olmasının nedenleri: (1) boş tahtanın haritası her zaman 50.000 örnekle hesaplanır; (2) bir isabetten sonra örnekler isabetin çevresinde toplanır ve en olası komşu az örnekle de doğru seçilir; (3) oyunun sonuna doğru yerleşim sayısı azalınca ajan tam sayıma geçer, bu kısım N'den bağımsızdır.
- **Karar süresi de N ile çok az artıyor:** sürenin büyük kısmı oyun sonundaki tam sayımdan ve CSP'nin kurulmasından geliyor. (Süreler 14 paralel süreçte ölçüldüğü için tek başına çalıştırmadakinden yüksektir.)
- **Seçim kuralı:** en büyük N ile aynı tahtalarda anlamlı biçimde kötü olmayan ve olasılık tahmininin en kötü durum standart hatası 0,5/√N ≤ 0.016 olan en küçük N. 8x8: N=1000, 10x10: N=1000. Ajanın varsayılanı **N=1000** (`amiral_batti/agents/probabilistic.py`, `DEFAULT_SAMPLES`). Doğruluk ölçütü, ısı haritasının ve olasılıkların kendisinin de güvenilir olması içindir; yalnızca atış sayısına bakılsaydı N=25 de yeterdi.
